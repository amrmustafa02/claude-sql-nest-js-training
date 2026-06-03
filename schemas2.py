from erdgen import make_erd

# 11. E-Learning / LMS (complex)
make_erd("erd_11_lms.svg", 880, 520, {
 "INSTRUCTOR":{"x":30,"y":50,"attrs":[("instructor_id","pk"),("name",""),("email","")]},
 "COURSE":{"x":330,"y":50,"attrs":[("course_id","pk"),("instructor_id","fk"),("title",""),("price","")]},
 "MODULE":{"x":650,"y":50,"attrs":[("module_id","pk"),("course_id","fk"),("title",""),("position","")]},
 "LESSON":{"x":650,"y":240,"attrs":[("lesson_id","pk"),("module_id","fk"),("title",""),("video_url","")]},
 "STUDENT":{"x":30,"y":260,"attrs":[("student_id","pk"),("name",""),("email","")]},
 "ENROLLMENT":{"x":330,"y":240,"attrs":[("student_id","fk"),("course_id","fk"),("enrolled_at",""),("progress","")]},
 "PAYMENT":{"x":120,"y":420,"attrs":[("payment_id","pk"),("student_id","fk"),("course_id","fk"),("amount","")]},
 "REVIEW":{"x":430,"y":420,"attrs":[("student_id","fk"),("course_id","fk"),("rating",""),("comment","")]},
 "COURSE_PREREQ":{"x":680,"y":420,"attrs":[("course_id","fk"),("prereq_id","fk")]},
},[("INSTRUCTOR","COURSE","1","N"),("COURSE","MODULE","1","N"),("MODULE","LESSON","1","N"),
   ("STUDENT","ENROLLMENT","1","N"),("COURSE","ENROLLMENT","1","N"),
   ("STUDENT","PAYMENT","1","N"),("COURSE","PAYMENT","1","N"),
   ("STUDENT","REVIEW","1","N"),("COURSE","REVIEW","1","N"),
   ("COURSE","COURSE_PREREQ","1","N")])

# 12. Ride-Sharing (complex)
make_erd("erd_12_rideshare.svg", 880, 520, {
 "USERS":{"x":30,"y":60,"attrs":[("user_id","pk"),("name",""),("email",""),("role","")]},
 "DRIVER":{"x":30,"y":260,"attrs":[("driver_id","pk"),("user_id","fk"),("license_no","")]},
 "VEHICLE":{"x":30,"y":420,"attrs":[("vehicle_id","pk"),("driver_id","fk"),("plate",""),("model","")]},
 "TRIP":{"x":360,"y":150,"attrs":[("trip_id","pk"),("rider_id","fk"),("driver_id","fk"),("fare",""),("status","")]},
 "PAYMENT":{"x":660,"y":50,"attrs":[("payment_id","pk"),("trip_id","fk"),("amount",""),("method","")]},
 "RATING":{"x":660,"y":220,"attrs":[("trip_id","fk"),("rater_id","fk"),("ratee_id","fk"),("score","")]},
 "TRIP_PROMO":{"x":360,"y":400,"attrs":[("trip_id","fk"),("promo_id","fk")]},
 "PROMO":{"x":660,"y":400,"attrs":[("promo_id","pk"),("code",""),("discount","")]},
},[("USERS","DRIVER","1","1"),("DRIVER","VEHICLE","1","N"),
   ("USERS","TRIP","1","N"),("DRIVER","TRIP","1","N"),
   ("TRIP","PAYMENT","1","N"),("TRIP","RATING","1","N"),
   ("TRIP","TRIP_PROMO","1","N"),("PROMO","TRIP_PROMO","1","N")])

print("generated 2 complex ERDs")
