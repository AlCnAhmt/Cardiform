import turtle
import math

# Ekran ve çizim ayarları
turtle.speed(0)
turtle.bgcolor("black")
turtle.pensize(1)
turtle.hideturtle()

def draw_filled_circle(cx, cy, radius, line_spacing=2, color="white"):
    """
    Belirli merkez ve yarıçapta bir daireyi yatay tarama ile doldurur.
    """
    current_color = turtle.pencolor()
    turtle.pencolor(color)

    min_y = cy - radius
    max_y = cy + radius

    for y_coord in range(math.ceil(min_y), math.floor(max_y) + 1, line_spacing):
        delta_y_sq = (y_coord - cy) ** 2
        if delta_y_sq > radius ** 2:
            continue
        half_width = math.sqrt(radius**2 - delta_y_sq)
        x1 = cx - half_width
        x2 = cx + half_width
        turtle.penup()
        turtle.goto(x1, y_coord)
        turtle.pendown()
        turtle.goto(x2, y_coord)

    turtle.pencolor(current_color)


def draw_club_symbol(tip_x, tip_y, lobe_radius, line_spacing=2, color="white"):
    """
    Sinek (♣) sembolünün üç lobunu çizer.
    Loblar, verilen (tip_x, tip_y) noktasının hemen üstüne oturacak şekilde ayarlanır.
    """
    radius = lobe_radius
    # Yan lob merkezlerinin x kaydırması
    x_spacing_for_side_lobes = radius * 1
    # Yan lob merkezlerinin y koordinatı:
    # Yan lobların en alt noktası tip_y olduğu için, merkez = tip_y + radius
    side_lobes_center_y = tip_y + radius

    # Sol yan lob
    sl_left_center_x = tip_x - x_spacing_for_side_lobes
    draw_filled_circle(sl_left_center_x, side_lobes_center_y, radius, line_spacing, color)

    # Sağ yan lob
    sl_right_center_x = tip_x + x_spacing_for_side_lobes
    draw_filled_circle(sl_right_center_x, side_lobes_center_y, radius, line_spacing, color)

    # Üst lobun merkezi:
    top_lobe_y_offset = radius * 1
    tl_center_y = side_lobes_center_y + top_lobe_y_offset
    tl_center_x = tip_x
    draw_filled_circle(tl_center_x, tl_center_y, radius, line_spacing, color)


def draw_curved_triangle_symmetric(tip_x, tip_y, base_half_width, line_spacing=4, color="white"):
    """
    Sinek loblarının oturduğu tepe noktasına göre hizalanmış kavisli üçgen çizer ve
    içine yatay tarama ile dolgu yapar.
    """
    current_pen_color = turtle.pencolor()
    turtle.pencolor(color)

    top_vertex = (tip_x, tip_y)

    # Üçgenin taban yüksekliğini tip_y'den bağımsız sabit slice yerine,
    # biraz daha aşağıda ayarlamak için aşağıdaki değeri kullanıyoruz.
    triangle_base_y = tip_y - (base_half_width * 1.2)  # Görsel orantı, base_half_width'e göre

    bottom_left_vertex  = (tip_x - base_half_width, triangle_base_y)
    bottom_right_vertex = (tip_x + base_half_width, triangle_base_y)

    # Bézier kontrol noktaları
    control_x_abs = base_half_width * (35.0 / 85.0)
    control_y_ratio = 0.7
    control_y = tip_y - control_y_ratio * (tip_y - triangle_base_y)

    control_left  = (tip_x - control_x_abs, control_y)
    control_right = (tip_x + control_x_abs, control_y)

    num_points = 100

    # Sol kenar eğrisi (bottom_left → control_left → top)
    points_left_curve = []
    for i in range(num_points + 1):
        t = i / num_points
        xL = (1 - t)**2 * bottom_left_vertex[0] + 2*(1 - t)*t*control_left[0] + t**2 * top_vertex[0]
        yL = (1 - t)**2 * bottom_left_vertex[1] + 2*(1 - t)*t*control_left[1] + t**2 * top_vertex[1]
        points_left_curve.append((xL, yL))

    # Sağ kenar eğrisi (top → control_right → bottom_right)
    points_right_curve = []
    for i in range(num_points + 1):
        t = i / num_points
        xR = (1 - t)**2 * top_vertex[0] + 2*(1 - t)*t*control_right[0] + t**2 * bottom_right_vertex[0]
        yR = (1 - t)**2 * top_vertex[1] + 2*(1 - t)*t*control_right[1] + t**2 * bottom_right_vertex[1]
        points_right_curve.append((xR, yR))

    # Outline segmentlerini oluştur
    outline_segments = []
    for i in range(len(points_left_curve) - 1):
        outline_segments.append((points_left_curve[i], points_left_curve[i + 1]))
    for i in range(len(points_right_curve) - 1):
        outline_segments.append((points_right_curve[i], points_right_curve[i + 1]))
    outline_segments.append((points_right_curve[-1], points_left_curve[0]))

    # Konturu çiz
    turtle.penup()
    turtle.goto(points_left_curve[0])
    turtle.pendown()
    for (x, y) in points_left_curve[1:]:
        turtle.goto(x, y)
    for (x, y) in points_right_curve[1:]:
        turtle.goto(x, y)
    turtle.goto(points_left_curve[0])

    # Dolgu (scanline)
    all_vertices = points_left_curve + points_right_curve
    all_vertices.extend([bottom_left_vertex, bottom_right_vertex, top_vertex])
    min_tri_y = min(v[1] for v in all_vertices)
    max_tri_y = max(v[1] for v in all_vertices)

    for scan_y in range(math.ceil(min_tri_y), math.floor(max_tri_y) + 1, line_spacing):
        x_hits = []
        for (p1, p2) in outline_segments:
            (x1, y1), (x2, y2) = p1, p2
            if y1 == y2:
                continue
            if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                ix = x1 + (x2 - x1) * (scan_y - y1) / (y2 - y1)
                x_hits.append(ix)
        if not x_hits:
            continue
        x_hits = sorted(set(x_hits))
        for k in range(0, len(x_hits) - 1, 2):
            turtle.penup()
            turtle.goto(x_hits[k], scan_y)
            turtle.pendown()
            turtle.goto(x_hits[k + 1], scan_y)

    turtle.pencolor(current_pen_color)


# ——————————————————————————————
# ANA PROGRAM
# ——————————————————————————————

LINE_SPACING = 2
SYMBOL_COLOR = "#f73434"

# Lobların yarıçapını büyütüyoruz
CLUB_LOBE_RADIUS = 60

# Üçgenin taban yarı-genişliğini loblara göre ayarla:
# Yan lobların x yayılımı = radius*0.9; + radius kadar ek sol/sağ
triangle_base_half_width = (CLUB_LOBE_RADIUS * 0.9) + CLUB_LOBE_RADIUS

# Turtle rengini sinek sembolü ve üçgen için ayarla
turtle.color(SYMBOL_COLOR)


draw_curved_triangle_symmetric(
    tip_x=0,
    tip_y=0,
    base_half_width=triangle_base_half_width,
    line_spacing=LINE_SPACING,
    color=SYMBOL_COLOR
)


draw_club_symbol(
    tip_x=0,
    tip_y=-CLUB_LOBE_RADIUS * 0.88 ,  
    lobe_radius=CLUB_LOBE_RADIUS,
    line_spacing=LINE_SPACING,
    color=SYMBOL_COLOR
)

turtle.done()
