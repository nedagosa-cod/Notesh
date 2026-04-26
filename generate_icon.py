from PIL import Image, ImageDraw

image = Image.new('RGB', (256, 256), color=(45, 45, 45))
d = ImageDraw.Draw(image)

# Dibujar un borde interior
d.rectangle([10, 10, 246, 246], outline=(200, 200, 200), width=8)

# Dibujar la "N"
d.text((80, 50), "N", fill=(255, 255, 255), font=None, align="center")
# Pillow's default font is tiny, let's just make it simple or not use text and just draw a simple note icon.

# Vamos a dibujar unas lineas simulando texto
d.rectangle([50, 60, 200, 80], fill=(200, 200, 200))
d.rectangle([50, 100, 200, 120], fill=(200, 200, 200))
d.rectangle([50, 140, 150, 160], fill=(200, 200, 200))

image.save('notesh.ico', format='ICO', sizes=[(256, 256)])
