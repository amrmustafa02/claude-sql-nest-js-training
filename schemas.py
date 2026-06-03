from erdgen import make_erd

# 1. Library
make_erd("erd_01_library.svg", 640, 300, {
 "MEMBER":{"x":30,"y":60,"attrs":[("member_id","pk"),("name",""),("email",""),("join_date","")]},
 "BOOK":{"x":440,"y":60,"attrs":[("book_id","pk"),("title",""),("author",""),("isbn","")]},
 "LOAN":{"x":235,"y":190,"attrs":[("loan_id","pk"),("member_id","fk"),("book_id","fk"),("loan_date",""),("due_date","")]},
},[("MEMBER","LOAN","1","N"),("BOOK","LOAN","1","N")])

# 2. Online Store
make_erd("erd_02_store.svg", 720, 340, {
 "CUSTOMER":{"x":30,"y":60,"attrs":[("customer_id","pk"),("name",""),("email",""),("city","")]},
 "ORDERS":{"x":290,"y":60,"attrs":[("order_id","pk"),("customer_id","fk"),("order_date",""),("status","")]},
 "ORDER_ITEM":{"x":290,"y":210,"attrs":[("order_id","fk"),("product_id","fk"),("quantity",""),("unit_price","")]},
 "PRODUCT":{"x":540,"y":210,"attrs":[("product_id","pk"),("name",""),("price",""),("stock","")]},
},[("CUSTOMER","ORDERS","1","N"),("ORDERS","ORDER_ITEM","1","N"),("PRODUCT","ORDER_ITEM","1","N")])

# 3. University
make_erd("erd_03_university.svg", 720, 360, {
 "DEPARTMENT":{"x":30,"y":150,"attrs":[("dept_id","pk"),("dept_name","")]},
 "STUDENT":{"x":280,"y":40,"attrs":[("student_id","pk"),("name",""),("dept_id","fk")]},
 "COURSE":{"x":280,"y":230,"attrs":[("course_id","pk"),("title",""),("credits",""),("dept_id","fk")]},
 "ENROLLMENT":{"x":540,"y":130,"attrs":[("student_id","fk"),("course_id","fk"),("semester",""),("grade","")]},
},[("DEPARTMENT","STUDENT","1","N"),("DEPARTMENT","COURSE","1","N"),("STUDENT","ENROLLMENT","1","N"),("COURSE","ENROLLMENT","1","N")])

# 4. Hospital (weak entity DEPENDENT)
make_erd("erd_04_hospital.svg", 720, 360, {
 "DOCTOR":{"x":30,"y":60,"attrs":[("doctor_id","pk"),("name",""),("specialty","")]},
 "PATIENT":{"x":500,"y":60,"attrs":[("patient_id","pk"),("name",""),("birth_date","")]},
 "APPOINTMENT":{"x":265,"y":60,"attrs":[("appt_id","pk"),("doctor_id","fk"),("patient_id","fk"),("appt_time","")]},
 "DEPENDENT":{"x":500,"y":220,"attrs":[("patient_id","fk"),("dep_name","pk"),("relationship","")]},
},[("DOCTOR","APPOINTMENT","1","N"),("PATIENT","APPOINTMENT","1","N"),("PATIENT","DEPENDENT","1","N")])

# 5. Banking
make_erd("erd_05_banking.svg", 700, 300, {
 "CUSTOMER":{"x":30,"y":90,"attrs":[("customer_id","pk"),("name",""),("ssn","")]},
 "ACCOUNT":{"x":300,"y":90,"attrs":[("account_id","pk"),("customer_id","fk"),("balance",""),("type","")]},
 "TXN":{"x":540,"y":90,"attrs":[("txn_id","pk"),("account_id","fk"),("amount",""),("txn_date","")]},
},[("CUSTOMER","ACCOUNT","1","N"),("ACCOUNT","TXN","1","N")])

# 6. Hotel
make_erd("erd_06_hotel.svg", 720, 340, {
 "GUEST":{"x":30,"y":120,"attrs":[("guest_id","pk"),("name",""),("phone","")]},
 "RESERVATION":{"x":280,"y":120,"attrs":[("res_id","pk"),("guest_id","fk"),("room_id","fk"),("check_in",""),("check_out","")]},
 "ROOM":{"x":540,"y":40,"attrs":[("room_id","pk"),("room_no",""),("type_id","fk")]},
 "ROOM_TYPE":{"x":540,"y":210,"attrs":[("type_id","pk"),("type_name",""),("rate","")]},
},[("GUEST","RESERVATION","1","N"),("ROOM","RESERVATION","1","N"),("ROOM_TYPE","ROOM","1","N")])

# 7. Social Media (self ref + likes)
make_erd("erd_07_social.svg", 720, 380, {
 "USERS":{"x":30,"y":150,"attrs":[("user_id","pk"),("username",""),("email","")]},
 "FOLLOWS":{"x":30,"y":300,"attrs":[("follower_id","fk"),("followee_id","fk")]},
 "POST":{"x":300,"y":60,"attrs":[("post_id","pk"),("user_id","fk"),("content",""),("created_at","")]},
 "COMMENT":{"x":300,"y":240,"attrs":[("comment_id","pk"),("post_id","fk"),("user_id","fk"),("text","")]},
 "LIKES":{"x":540,"y":150,"attrs":[("user_id","fk"),("post_id","fk")]},
},[("USERS","FOLLOWS","1","N"),("USERS","POST","1","N"),("POST","COMMENT","1","N"),("USERS","COMMENT","1","N"),("USERS","LIKES","1","N"),("POST","LIKES","1","N")])

# 8. Company HR (self ref manager)
make_erd("erd_08_hr.svg", 680, 320, {
 "DEPARTMENT":{"x":30,"y":110,"attrs":[("dept_id","pk"),("dept_name",""),("mgr_id","fk")]},
 "EMPLOYEE":{"x":340,"y":60,"attrs":[("emp_id","pk"),("name",""),("salary",""),("dept_id","fk"),("manager_id","fk")]},
},[("DEPARTMENT","EMPLOYEE","1","N"),("EMPLOYEE","DEPARTMENT","1","1")])

# 9. Streaming / Movies
make_erd("erd_09_movies.svg", 720, 360, {
 "GENRE":{"x":30,"y":150,"attrs":[("genre_id","pk"),("name","")]},
 "MOVIE":{"x":270,"y":40,"attrs":[("movie_id","pk"),("title",""),("year",""),("genre_id","fk")]},
 "ACTOR":{"x":540,"y":40,"attrs":[("actor_id","pk"),("name","")]},
 "MOVIE_CAST":{"x":540,"y":200,"attrs":[("movie_id","fk"),("actor_id","fk"),("role","")]},
 "RATING":{"x":270,"y":210,"attrs":[("user_id","fk"),("movie_id","fk"),("score","")]},
},[("GENRE","MOVIE","1","N"),("MOVIE","MOVIE_CAST","1","N"),("ACTOR","MOVIE_CAST","1","N"),("MOVIE","RATING","1","N")])

# 10. Airline (two FKs to AIRPORT)
make_erd("erd_10_airline.svg", 720, 360, {
 "AIRPORT":{"x":30,"y":140,"attrs":[("airport_code","pk"),("name",""),("city","")]},
 "FLIGHT":{"x":290,"y":140,"attrs":[("flight_id","pk"),("origin","fk"),("destination","fk"),("depart_time","")]},
 "PASSENGER":{"x":540,"y":40,"attrs":[("passenger_id","pk"),("name",""),("passport","")]},
 "BOOKING":{"x":540,"y":210,"attrs":[("flight_id","fk"),("passenger_id","fk"),("seat",""),("price","")]},
},[("AIRPORT","FLIGHT","1","N"),("FLIGHT","BOOKING","1","N"),("PASSENGER","BOOKING","1","N")])

print("generated 10 ERDs")
