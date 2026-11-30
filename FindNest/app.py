import os
import math
from datetime import date,timedelta,datetime, timezone
import uuid

from dotenv import load_dotenv
from flask import (Flask,flash,redirect,render_template,request,url_for,session,jsonify,abort)
from psycopg.errors import UniqueViolation
from werkzeug.security import (check_password_hash,generate_password_hash)
from werkzeug.utils import secure_filename
from flask_wtf.csrf import CSRFProtect
from db import get_db_connection
import secrets
import hashlib
import hmac
import logging


from email_utils import send_reset_email

load_dotenv()

app = Flask(__name__,template_folder="templates",static_folder="static")

UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads", "items" )
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
csrf = CSRFProtect(app)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (os.environ.get("COOKIE_SECURE", "true").lower() == "true")


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_filename(filename):
    if "." in filename and (filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS):
        return True
    return False


@app.after_request
def add_reset_security_headers(response):

    if request.endpoint in ("forgot", "reset_password"):
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"

    return response

"""

Referrer-Policy: no-referrer -> Prevents the browser from sending the reset-page URL, including its token, in the Referer header when navigating away or loading resources.
Cache-Control: no-store	Tells browsers and intermediaries not to store the response in caches.


"""


@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        login_value = request.form.get('loginData',"").strip()
        password = request.form.get('password',"")
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("select id,username,password_hash,role from users where username = %s or email=%s ", (login_value,login_value,))
                user = cursor.fetchone()
                if user is None:
                    flash("Invalid Username/email or password","error")
                    return redirect(url_for('login'))
                else:
                    if check_password_hash(user['password_hash'],password):
                        username = user['username']
                        session['user_id'] = user['id']
                        session['username'] = user['username']
                        session['role'] = user['role']
                        session.permanent = True
                        cursor.execute(
                            """
                                UPDATE users
                                set last_login = CURRENT_TIMESTAMP
                                where username = %s 
                            """,(username,)
                        )
                        connection.commit()
                        return redirect(url_for('dashboard',section_name='lost-found'))
                    else:
                        flash("Invalid Username or password","error")
                        return redirect(url_for('login'))   
                                         
    return render_template('login.html')




@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

#Helper FUNCTION — Generate secure reset token - secrets.token_urlsafe(32) generates a cryptographically secure random token containing 32 bytes of randomness.
def generate_reset_token():
    return secrets.token_urlsafe(32)

#Helper FUNCTION— Hash the token -> This produces a 64-character hexadecimal hash, matching the PostgreSQL column
def hash_reset_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()



@app.route("/forgot", methods=["GET", "POST"])
def forgot():

    if request.method == "POST":
   
        email = request.form.get("email", "").strip().lower()

        if not email or len(email) > 254:
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("forgot"))

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, email FROM users WHERE LOWER(email) = %s", (email,))
                user = cursor.fetchone()

        if user:
            token = generate_reset_token()
            token_hash = hash_reset_token(token)

            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM password_reset_tokens WHERE user_id = %s", (user["id"],))
                    cursor.execute("INSERT INTO password_reset_tokens (user_id, token_hash, expires_at) VALUES (%s, %s, NOW() + INTERVAL '15 minutes')", (user["id"], token_hash))

                connection.commit()

            reset_link = url_for("reset_password", token=token, _external=True)

            try:
                send_reset_email(user["email"], reset_link)
            except Exception:
                app.logger.exception("Could not send password reset email")

        flash("If an account exists with that email, a password reset link will be sent.", "success")
        return redirect(url_for("forgot"))

    return render_template("forgot.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):


    token_hash = hash_reset_token(token)

    if request.method == "GET":

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT user_id FROM password_reset_tokens WHERE token_hash = %s AND expires_at > NOW()", (token_hash,))
                reset_record = cursor.fetchone()

        if not reset_record:
            flash("This password reset link is invalid or expired.", "error")
            return redirect(url_for("forgot"))

        return render_template("reset_password.html", token=token)

    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if len(password) < 12:
        flash("Password must contain at least 12 characters.", "error")
        return redirect(url_for("reset_password", token=token))

    if password != confirm_password:
        flash("Passwords do not match.", "error")
        return redirect(url_for("reset_password", token=token))

    password_hash = generate_password_hash(password)

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT user_id FROM password_reset_tokens WHERE token_hash = %s AND expires_at > NOW() FOR UPDATE", (token_hash,))
            reset_record = cursor.fetchone()

            if not reset_record:
                flash("This password reset link is invalid or expired.", "error")
                return redirect(url_for("forgot"))

            user_id = reset_record["user_id"]

            cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (password_hash, user_id))
            cursor.execute("DELETE FROM password_reset_tokens WHERE user_id = %s", (user_id,))

        connection.commit()

    session.clear()
    flash("Your password has been reset successfully. Please log in.", "success")
    return redirect(url_for("login"))


@app.route("/create", methods=["GET","POST"])
def create():
    if request.method == "POST":
        fullname = request.form.get('fullname',"").strip()
        username = request.form.get('username',"").strip()
        password = request.form.get('password',"")
        email = request.form.get('email',"").strip()
        account_number = request.form.get('account_number',"").strip()
        contact_number = request.form.get('contact_number',"").strip()
        if not password:
            flash("Password is Empty!","error")
            return redirect(url_for('create'))  
        else:       
            password_h = generate_password_hash(password)        
        if not fullname:
            flash("Fullname is Required !","error")
            return redirect(url_for('create')) 
        elif not username:
            flash("Username is Required !","error")
            return redirect(url_for('create')) 
        elif not email:
            flash("Email is Required !","error")
            return redirect(url_for('create')) 
        elif not account_number:
            flash("Account Number is Required !","error")
            return redirect(url_for('create')) 
        elif not contact_number:
            flash("contact Number is Required !","error")
            return redirect(url_for('create'))         
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("select username from users where username = %s",(username,))
                ans = cursor.fetchone()
                if ans :
                    flash("username already exists!","error")
                    return redirect(url_for('create'))
                
                cursor.execute("select email from users where email = %s",(email,))                     
                ans = cursor.fetchone()
                if ans :
                    flash("Email already exists!","error")
                    return redirect(url_for('create'))   

                cursor.execute(
                    """
                        INSERT INTO users(username,password_hash,email,full_name,account_number,contact_number)
                        VALUES (%s,%s,%s,%s,%s,%s)
                    """,(username,password_h,email,fullname,account_number,contact_number))
            connection.commit()
        flash("Account created successfully!","success")
        return redirect(url_for('login'))

    return render_template('create.html')

@app.route("/dashboard", defaults={"section_name": "lost-found"})
@app.route("/dashboard/<section_name>")
def dashboard(section_name = 'lost-found'):
    if "user_id" not in session:
        flash("Please Login again","error")
        return redirect(url_for('login'))
    
    if request.method == 'GET':
        user_id = session["user_id"]
        role = session['role']

        member_page = request.args.get("member_page", 1, type=int)
        if member_page < 1:
            member_page = 1
        members_per_page = 6
        per_page = 4
        member_offset = (member_page - 1) * members_per_page
        member_search = request.args.get("search", "").strip()
        search_value = "%" + member_search + "%"
        
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(" select * from view_item_details  where  status in ('OPEN','MATCHED') order by created_at desc LIMIT %s",(per_page,))
                posts = cursor.fetchall()
                cursor.execute(" select username,full_name,contact_number,email from users where id = %s",(user_id,))
                profile = cursor.fetchall()

                cursor.execute(" select * from view_item_details  where  status in ('OPEN','MATCHED','PENDING') and reporter_id=%s order by created_at desc",(user_id,))
                active = cursor.fetchall()

                cursor.execute(" select * from view_item_details  where  status in ('CLOSED','RETURNED') and owner_id=%s order by created_at desc",(user_id,))
                history = cursor.fetchall()

                cursor.execute(" select * from view_item_details  where  status in ('PENDING') order by created_at desc")
                approve = cursor.fetchall()

                cursor.execute("select * from user_profiles where full_name ILIKE %s order by full_name ASC LIMIT %s OFFSET %s",(search_value,members_per_page,member_offset,))
                members = cursor.fetchall()

                cursor.execute("select count(*) from user_profiles where full_name ILIKE %s",(search_value,))
                total_records = cursor.fetchone()
                total_pages = math.ceil(total_records['count'] / members_per_page )
        
             
                return render_template(
                    'dashboard.html',
                    username=session['username'],
                    posts=posts,
                    profile=profile,
                    active=active,
                    history=history,
                    role=role,
                    approve=approve,
                    section_name=section_name,
                    members=members,
                    member_page=member_page,
                    total_pages=total_pages,
                    member_search=member_search
                )



@app.route("/report",methods=['POST'])
def report_items():
    if "user_id" not in session:
        return redirect(url_for('login'))
    role = session['role']
    reporter_id = session["user_id"]
    item_type = request.form.get("item_type")

    category_id = request.form.get("category_id")

    location_id = request.form.get("location_id")

    event_date = request.form.get("event_date")

    lost_date = None
    found_date = None
    if item_type == 'LOST':
        lost_date = event_date
    elif item_type == 'FOUND':
        found_date = event_date

    title = request.form.get("title", "").strip()

    description = request.form.get("description","").strip()

    images = request.files.getlist("images")

    if len(images) > 2:
        flash("Only Max 2 allowed","error")
        return redirect(url_for("dashboard"))

    if not images or images[0].filename == "":
        flash("Please upload at least one image.", "error")
        return redirect(url_for("dashboard"))

    image_url = []
    for image in images:
        org_filename = secure_filename(image.filename).lower()
        if not allowed_filename(org_filename):
            flash("incorrect naming convention for file", "error")
            return redirect(url_for("dashboard"))
        else:
            extension = os.path.splitext(org_filename)[1]
            filename = f"{uuid.uuid4().hex}{extension}"
            image.save(os.path.join(app.config["UPLOAD_FOLDER"],filename))
            filepath = f"uploads/items/{filename}" 
            image_url.append(filepath)
    


    with get_db_connection() as connection:
        with connection.cursor() as cursor:
                cursor.execute(
                    """
                        INSERT INTO items(item_type,reporter_id,category_id,location_id,title,description,lost_date,found_date)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                        RETURNING item_id
                    """,(item_type,reporter_id,category_id,location_id,title,description,lost_date,found_date)
                )
                result = cursor.fetchone()
                item_id = result['item_id']


                for url in image_url:
                    cursor.execute(
                        """
                            INSERT INTO item_images (item_id,image_url)
                            VALUES (%s,%s)
                        """,(item_id,url)
                    )
                connection.commit()
                flash("Report created.", "success")
                return redirect(url_for('dashboard', section_name="MyProfile"))      


@app.route('/delete', methods=['POST'])
def delete_post():
    if "user_id" not in session:
        flash("Please Login again","error")
        return redirect(url_for('login'))
    user_id = session['user_id']
    item_id = request.form.get('item_id')
    role = session['role']    

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM items WHERE item_id = %s and reporter_id=%s",(item_id,user_id))
            connection.commit()
            flash("Post deleted.", "success")
            return redirect(url_for("dashboard"))
                   

@app.route('/edit', methods=['GET','POST'])
def edit_post():
    if "user_id" not in session:
        flash("Please Login again","error")
        return redirect(url_for('login'))

    user_id = session["user_id"]
    role = session['role']
    if request.method == 'GET':
        item_id = request.args.get('item_id')
        with get_db_connection() as connection:
            with connection.cursor() as cursor:    
                cursor.execute(" select * from view_item_details  where  item_id = %s and reporter_id=%s order by created_at desc",(item_id,user_id,))
                post = cursor.fetchone()
                return render_template('edit_post.html',post = post)

    reporter_id = session["user_id"]
    item_id = request.form.get("item_id")
    item_type = request.form.get("item_type")

    category_id = request.form.get("category_id")

    location_id = request.form.get("location_id")

    event_date = request.form.get("event_date")

    lost_date = None
    found_date = None
    if item_type == 'LOST':
        lost_date = event_date
    elif item_type == 'FOUND':
        found_date = event_date

    title = request.form.get("title", "").strip()

    description = request.form.get(
        "description",
        ""
    ).strip()

    
    remove_images = request.form.getlist("remove_images")
    new_images = request.files.getlist("new_images")
    new_images = [
        image for image in new_images 
        if image.filename
    ]

    with get_db_connection() as connection:
        with connection.cursor() as cursor:    
            cursor.execute(" select * from view_item_details where  item_id = %s and reporter_id=%s",(item_id,user_id,))
            post = cursor.fetchone()

            if post is None:
                flash("Post not found.", "error")
                return redirect(url_for("dashboard"))
                            
            current_images = post["image_url"] or []

            # CHANGED: only accept removals for images that belong to this post
            # (stops a tampered form from deleting other files via os.remove)
            remove_images = [image for image in remove_images if image in current_images]

            remaining_images = []
            for image in current_images:
                if image not in remove_images:
                    remaining_images.append(image)

            added_images = []   # CHANGED: track newly uploaded images separately

            if len(new_images) + len(remaining_images) > 2:
                flash('Only Maximum of 2 images allowed',"error")
                return render_template('edit_post.html',post = post)   

            for image in new_images:
                org_filename = secure_filename(image.filename).lower()
                if not allowed_filename(org_filename):
                    flash("Incorrect naming of files","error")
                    return render_template('edit_post.html',post = post)
                else:
                    extension = os.path.splitext(org_filename)[1]
                    filename = f"{uuid.uuid4().hex}{extension}"
                    image.save(os.path.join(app.config["UPLOAD_FOLDER"],filename))
                    filepath = f"uploads/items/{filename}"
                    added_images.append(filepath)   # CHANGED
                            

            cursor.execute(
                """
                    UPDATE items
                    SET item_type = %s,category_id = %s,location_id = %s,title =%s,description= %s,lost_date = %s,found_date = %s
                    WHERE reporter_id =%s and item_id = %s """,(item_type,category_id,location_id,title,description,lost_date,found_date,reporter_id,item_id)
            )

            # CHANGED: delete removed image rows, insert new ones
            if remove_images:
                cursor.execute(
                    "DELETE FROM item_images WHERE item_id = %s AND image_url = ANY(%s)",
                    (item_id, remove_images)
                )

            for url in added_images:
                cursor.execute(
                    "INSERT INTO item_images (item_id, image_url) VALUES (%s, %s)",
                    (item_id, url)
                )

            connection.commit()
            for image in remove_images:
                filepath = os.path.join(app.static_folder,image)
                if os.path.exists(filepath):
                    os.remove(filepath)


            flash("Post Updated","success")
            return redirect(url_for('dashboard', section_name="MyProfile"))                           
    

@app.route('/approve_post',methods=['POST'])
def approve_post():
    if "user_id" not in session:
        flash("Please Login again","error")
        return redirect(url_for('login'))

    if session.get("role") != "ADMIN":
        flash("You are not authorized to approve posts.", "error")
        return redirect(url_for('dashboard'))

    item_id = request.form.get('item_id')

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                    UPDATE items 
                    SET STATUS = 'OPEN'
                    WHERE item_id = %s and STATUS='PENDING' """,(item_id,)
            )
            connection.commit()
            flash("STATUS SUCCESSFULLY UPDATED TO OPEN !!!","success")
            return redirect(url_for('dashboard', section_name="approve"))                           
    
@app.route("/api/posts")
def get_posts():

    if "user_id" not in session:
        return jsonify({
            "error": "Not Authenticated"
        }), 401


    # -----------------------------
    # PAGINATION
    # -----------------------------

    page = request.args.get(
        "page",
        1,
        type=int
    )

    per_page = 4

    offset = (page - 1) * per_page


    # -----------------------------
    # SEARCH + FILTER VALUES
    # -----------------------------

    search = request.args.get("search","").strip()

    item_type = request.args.get( "type","").strip()

    location = request.args.get("location","").strip()

    status = request.args.get("status","").strip()


    # -----------------------------
    # CONDITIONS
    # -----------------------------

    conditions = ["status IN ('OPEN', 'MATCHED')"]

    values = []


    # SEARCH
    if search:

        conditions.append(
            """
            (
                title ILIKE %s
                OR description ILIKE %s
            )
            """
        )

        search_value = (
            "%" + search + "%"
        )

        values.extend([
            search_value,
            search_value
        ])


    # LOST / FOUND
    if item_type:

        conditions.append(
            "item_type = %s"
        )

        values.append(
            item_type
        )


    # LOCATION
    if location:

        conditions.append(
            "location_id = %s"
        )

        values.append(
            location
        )


    # STATUS
    if status:

        conditions.append(
            "status = %s"
        )

        values.append(
            status
        )


    # -----------------------------
    # CREATE WHERE CLAUSE
    # -----------------------------

    where_clause = (
        " AND ".join(conditions)
    )


    # LIMIT + OFFSET parameters
    values.extend([
        per_page,
        offset
    ])


    query = f"""
        SELECT *
        FROM view_item_details

        WHERE {where_clause}

        ORDER BY
            created_at DESC,
            item_id DESC

        LIMIT %s
        OFFSET %s
    """


    with get_db_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(query,values)

            posts = cursor.fetchall()


    # -----------------------------
    # FORMAT DATES
    # -----------------------------

    formatted_posts = []


    for post in posts:

        post = dict(post)


        if post["lost_date"]:

            post["lost_date"] = (
                post["lost_date"].isoformat()
            )


        if post["found_date"]:

            post["found_date"] = (
                post["found_date"].isoformat()
            )


        formatted_posts.append(
            post
        )


    return jsonify(
        formatted_posts
    )



if __name__ == "__main__":
    app.run(host="0.0.0.0",debug=True)

