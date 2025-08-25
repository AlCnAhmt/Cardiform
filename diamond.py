import turtle


turtle.speed(0)  
turtle.hideturtle()
turtle.bgcolor("black")
turtle.pensize(2)
turtle.color("#f73434")  


for i in range(50):  
    x = i - 25  
    turtle.penup()
    turtle.goto(x * 2, 100 - abs(x) * 4)  
    turtle.pendown()
    turtle.goto(x * -2, -100 + abs(x) * 4)  


turtle.hideturtle()
turtle.done()