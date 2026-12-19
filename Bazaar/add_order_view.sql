CREATE OR REPLACE VIEW view_order_details
 AS
 SELECT i.order_id,
    o.user_id,
    i.product_id,
    i.product_name,
    i.unit_price,
    i.discount_percent,
    i.quantity,
    i.line_total
   FROM order_items i
     JOIN orders o ON o.id = i.order_id;