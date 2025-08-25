import turtle
import math

# Ayarlar (Settings)
turtle.speed(0)       # En hızlı hız
turtle.bgcolor("black")
turtle.pensize(1)
turtle.hideturtle()
turtle.color("#f73434") # Çizgi rengi ve dolgu çizgileri

def draw_filled_flipped_heart(center_x, center_y, scale=5, line_spacing=4):
    """
    Flipped (uçucu kısmı aşağı bakan) bir kalp çizer ve içine yatay tarama çizgileriyle doldurur.
    center_x, center_y: Kalbin merkez koordinatı
    scale: Kalbin genel boyut ölçeği
    line_spacing: Dolgu çizgileri arasındaki piksel mesafesi
    """
    def heart_x(t_deg):
        t = math.radians(t_deg)
        return 16 * (math.sin(t)**3) * scale

    def heart_y(t_deg):
        t = math.radians(t_deg)
        # Negatif işaretle kalp yukarı bakarken ters (uçucu aşağıda) hâle geliyor
        return -(13 * math.cos(t) - 5 * math.cos(2*t) - 
                 2 * math.cos(3*t) - math.cos(4*t)) * scale

    # 1) Kalbin dış hat noktalarını hesapla (0..360° arası)
    border_pts = []
    for deg in range(361):
        x = center_x + heart_x(deg)
        y = center_y + heart_y(deg)
        border_pts.append((x, y))

    # 2) Kalp konturunu çiz
    turtle.penup()
    turtle.goto(border_pts[0])
    turtle.pendown()
    for (x, y) in border_pts[1:]:
        turtle.goto(x, y)
    # (border_pts[360] == border_pts[0] olduğu için ayrıca kapatmaya gerek yok)

    # 3) Kalbin y aralığını bul
    min_y = min(p[1] for p in border_pts)
    max_y = max(p[1] for p in border_pts)

    # 4) Yatay tarama (scanline) ile içi dolgu
    #    scan_y, min_y'den max_y'ye kadar, line_spacing adımıyla ilerler
    for scan_y in range(math.ceil(min_y), math.floor(max_y) + 1, line_spacing):
        x_intersections = []
        # Border segmentleri boyunca tarama çizgisiyle kesişimleri bulalım
        for i in range(len(border_pts) - 1):
            (x1, y1) = border_pts[i]
            (x2, y2) = border_pts[i+1]

            # Segment yatay değilse ve scan_y değerini kesiyorsa
            if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                if y1 == y2:
                    continue
                # Doğrusal enterpolasyonla x kesişim noktasını bulun
                intersect_x = x1 + (x2 - x1) * (scan_y - y1) / (y2 - y1)
                x_intersections.append(intersect_x)
            # Eğer segment tam olarak scan_y üzerinde yataysa, uç noktayı alabiliriz
            elif abs(y1 - scan_y) < 1e-9:
                x_intersections.append(x1)

        if not x_intersections:
            continue

        # Aynı x değerlerinden kurtulup sıralayalım
        x_intersections = sorted(set(x_intersections))

        # Çiftler hâlinde çizgi çek
        for k in range(0, len(x_intersections) - 1, 2):
            x_start = x_intersections[k]
            x_end   = x_intersections[k+1]
            turtle.penup()
            turtle.goto(x_start, scan_y)
            turtle.pendown()
            turtle.goto(x_end, scan_y)

def draw_curved_triangle_symmetric(line_spacing=4):
    """
    Kalbin hemen altına gelecek şekilde konumlandırılmış, 
    sağ-sol kavisli ve yatay tarama ile dolu bir üçgen çizer.
    line_spacing: Dolgu çizgileri arasındaki piksel mesafesi
    """
    # —————————————————————————————————————————
    # 1) Kalbin en alt noktasını yaklaşık olarak bulalım:
    #    (Bu bilgi, üçgenin tepe noktasını kalbin hemen altına
    #     oturtmak için kullanılıyor.)
    #
    #    Kullanılan değerler, draw_filled_flipped_heart fonksiyonundaki
    #    hesaplamalara uygun; ancak burada basitçe t=0 noktasındaki y değeri
    #    kullanılarak “kalbin en alt noktası” tahmin ediliyor.
    #    Gerçek min_y çok küçük oynar ama t=0 yeterince yakın bir yaklaşımdır.
    #
    #    center_y = 100, scale = 8 olarak düşünürsek:
    #      heart_y(0) = -(13*1 -5*1 -2*1 -1) * 8 = - (13 -5 -2 -1)*8 = -5*8 = -40
    #      Dolayısıyla “en alt nokta” y = center_y + (-40) = 100 - 40 = 60.
    #
    kalp_alt_y = 58.04  # draw_filled_flipped_heart(0,100,8) için t=0 noktasının y değeri

    # 2) Üçgenin “tepe noktası” kalbin altına gelecek şekilde ayarlandı:
    top_vertex = (0, kalp_alt_y - 5)  
    # Yukarıdaki “-5” değeri, iki şekil arasında biraz boşluk bırakmak için konuldu.
    # İstersen bunu “-3” veya “-10” yaparak aralığı ayarlayabilirsin.

    # 3) Alt köşeleri sabit bırakabiliriz (istersen burayı da yukarı/aşağı kaydırabilirsin)
    bottom_left_vertex  = (-85, -95)
    bottom_right_vertex = (85, -95)

    # 4) Bézier kontrol noktaları, tepe ile alt köşeler arasındaki eğriyi tanımlıyor.
    #    Orijinal koda göre tepe y=85 iken control_y = -25 idi (fark 110).
    #    Şimdi tepe y=kalp_alt_y-5=55 olduğuna göre, control_y'leri
    #    benzer oranda aşağıya kaydırıyoruz:  (-25 - (85-55)) = -25 - 30 = -55
    control_left  = (-35, -55)
    control_right = (35,  -55)

    # 5) Eğri boyunca nokta sayısı (ne kadar yüksek olursa o kadar düzgün)
    num_points = 100

    # —————————————————————————————————————————
    # 6) Sol kenar eğrisi (bottom-left → control_left → top)
    points_left_curve = []
    for i in range(num_points + 1):
        t = i / num_points
        xL = (1 - t)**2 * bottom_left_vertex[0] + 2*(1 - t)*t*control_left[0] + t**2*top_vertex[0]
        yL = (1 - t)**2 * bottom_left_vertex[1] + 2*(1 - t)*t*control_left[1] + t**2*top_vertex[1]
        points_left_curve.append((xL, yL))

    # 7) Sağ kenar eğrisi (top → control_right → bottom-right)
    points_right_curve = []
    for i in range(num_points + 1):
        t = i / num_points
        xR = (1 - t)**2 * top_vertex[0] + 2*(1 - t)*t*control_right[0] + t**2*bottom_right_vertex[0]
        yR = (1 - t)**2 * top_vertex[1] + 2*(1 - t)*t*control_right[1] + t**2*bottom_right_vertex[1]
        points_right_curve.append((xR, yR))

    # 8) “outline_segments” listesi, üçgenin tüm kenar segmentlerini tutuyor
    outline_segments = []
    # - Sol eğri segmentleri
    for i in range(len(points_left_curve) - 1):
        outline_segments.append((points_left_curve[i], points_left_curve[i+1]))
    # - Sağ eğri segmentleri
    for i in range(len(points_right_curve) - 1):
        outline_segments.append((points_right_curve[i], points_right_curve[i+1]))
    # - Alt taban segmenti (bottom-right → bottom-left)
    outline_segments.append((points_right_curve[-1], points_left_curve[0]))

    # 9) Üçgenin dış hat konturunu çiz
    turtle.penup()
    turtle.goto(points_left_curve[0])  # Başlangıç = bottom-left
    turtle.pendown()
    #   a) Sol eğri
    for (x, y) in points_left_curve[1:]:
        turtle.goto(x, y)
    #   b) Sağ eğri
    for (x, y) in points_right_curve[1:]:
        turtle.goto(x, y)
    #   c) Alt taban
    turtle.goto(points_left_curve[0])

    # 10) Üçgenin yatay tarama ile içini doldur
    all_vertices = points_left_curve + points_right_curve
    min_tri_y = min(v[1] for v in all_vertices)
    max_tri_y = max(v[1] for v in all_vertices)

    for scan_y in range(math.ceil(min_tri_y), math.floor(max_tri_y) + 1, line_spacing):
        x_hits = []
        # Her segment ile tarama çizgisi kesişimlerini bul
        for (p1, p2) in outline_segments:
            (x1, y1) = p1
            (x2, y2) = p2
            if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                if y1 == y2:
                    continue
                ix = x1 + (x2 - x1) * (scan_y - y1) / (y2 - y1)
                x_hits.append(ix)
            elif abs(y1 - scan_y) < 1e-9:
                x_hits.append(x1)

        if not x_hits:
            continue
        x_hits = sorted(set(x_hits))
        # Çiftler halinde boşluksuz doldur
        for k in range(0, len(x_hits) - 1, 2):
            turtle.penup()
            turtle.goto(x_hits[k], scan_y)
            turtle.pendown()
            turtle.goto(x_hits[k+1], scan_y)


# —————————————————————————————————————————
# Ana program

LINE_SPACING = 2  # Dolgu çizgileri daha sık olsun diye 2 piksel aralık

# 1) Kalbi çiz (center=(0,100), scale=8)
draw_filled_flipped_heart(0, 100, scale=8, line_spacing=LINE_SPACING)

# 2) Üçgeni çiz (tepe, kalbin altına gelecek şekilde ayarlandı)
draw_curved_triangle_symmetric(line_spacing=LINE_SPACING)

turtle.done()
