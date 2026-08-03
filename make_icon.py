"""Generate EspremeRB.ico — a stylized press/squeeze mark in the app palette."""
from PIL import Image, ImageDraw

BG    = (20, 21, 14)     # #14150E warm near-black
LIME  = (190, 244, 65)   # #BEF441 squeeze accent
LIME2 = (166, 219, 40)   # #A6DB28
MUTED = (140, 144, 122)  # #8C907A

S = 1024  # work big, downsample for crispness
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# rounded square background
r = int(S * 0.22)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=BG)

cx = S // 2
top_plate_y = int(S * 0.30)
plate_h = int(S * 0.075)
plate_w_top = int(S * 0.58)
plate_w_bot = int(S * 0.40)  # narrower => "squeezed"

# top press plate
d.rounded_rectangle(
    [cx - plate_w_top // 2, top_plate_y,
     cx + plate_w_top // 2, top_plate_y + plate_h],
    radius=plate_h // 2, fill=LIME,
)

# bottom plate (the base it squeezes onto)
bot_plate_y = int(S * 0.66)
d.rounded_rectangle(
    [cx - plate_w_top // 2, bot_plate_y,
     cx + plate_w_top // 2, bot_plate_y + plate_h],
    radius=plate_h // 2, fill=LIME2,
)

# the squeezed body between plates (trapezoid, pinched in middle)
mid_y = (top_plate_y + plate_h + bot_plate_y) // 2
body = [
    (cx - plate_w_top // 2 + 30, top_plate_y + plate_h),
    (cx + plate_w_top // 2 - 30, top_plate_y + plate_h),
    (cx + plate_w_bot // 2, mid_y - 20),
    (cx + plate_w_top // 2 - 30, bot_plate_y),
    (cx - plate_w_top // 2 + 30, bot_plate_y),
    (cx - plate_w_bot // 2, mid_y - 20),
]
d.polygon(body, fill=(255, 255, 255, 235))

# down arrows on top plate hinting compression
ar = int(S * 0.05)
ay = top_plate_y - int(S * 0.085)
for dx in (-int(S * 0.13), 0, int(S * 0.13)):
    d.polygon(
        [(cx + dx - ar, ay), (cx + dx + ar, ay), (cx + dx, ay + ar)],
        fill=MUTED,
    )

sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
img.save("EspremeRB.ico", sizes=sizes)
print("wrote EspremeRB.ico")
