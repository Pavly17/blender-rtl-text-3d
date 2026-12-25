# SPDX-License-Identifier: GPL-3.0-or-later
"""The scenes in the readme: right-to-left text where designers really use it."""

import random
from math import cos, sin

import studio as st


def cafe_sign(fixed):
    """A shop sign: backlit brass letters on a plaster wall, in Arabic."""
    st.start(384)
    chance = random.Random(5)
    plaster = st.material("Plaster", (0.055, 0.062, 0.070), 0.85, grain=0.20, scale=2.5, bump=0.22)
    oak = st.material("Oak", (0.30, 0.15, 0.070), 0.45, grain=0.18, scale=5, bump=0.05)
    brass = st.material("Brass", (0.98, 0.66, 0.30), 0.34, metallic=1, uneven=0.05)
    st.box((30, 0.2, 14), (0, 0.1, 3), plaster, 0)
    # Oak slats below, closed by a thin brass rail.
    for i in range(110):
        st.box((0.075, 0.09, 3.0), (-6.5 + i * 0.12, -0.05, -0.62), oak, 0.012)
    st.box((30, 0.13, 0.035), (0, -0.06, 0.90), brass, 0.004)
    # The letters stand off the wall, and light behind them washes over it.
    text, font = "مقهى الحديقة", "DUBAI-MEDIUM.TTF"
    sign, width = st.lettering(text, font, brass, fixed, height=1.0, depth=0.07, edge=0.006)
    size = min(1, 4.7 / width)
    sign.scale = (size,) * 3
    sign.location = (0, -0.15, 1.98)
    halo, _ = st.lettering(text, font, st.glow("Halo", (1, 0.62, 0.30), 9), fixed, height=1.0, depth=0.01, edge=0)
    halo.scale = (size,) * 3
    halo.location = (0, -0.10, 1.98)
    # Late sun through a tree.
    leaf = st.material("Leaf", (0.05, 0.09, 0.03), 0.6)
    for _ in range(26):
        x, z = chance.uniform(-7.5, 1.5), chance.uniform(2.6, 8.5)
        for _ in range(14):
            blade = st.ball(1, (x + chance.gauss(0, 0.45), -4.2 + chance.gauss(0, 0.3), z + chance.gauss(0, 0.4)), leaf)
            length = chance.uniform(0.13, 0.24)
            blade.scale = (length, 0.01, length * 0.36)
            blade.rotation_euler = (0, chance.uniform(0.2, 1.3), chance.uniform(-0.5, 0.5))
    st.sun((0.52, 0.70, -0.42), 2.8, 2.2, (1, 0.80, 0.58))
    st.sky((0.50, 0.60, 0.80), 0.32)
    # Something bright for the brass to reflect, which does not light the wall.
    mirrored = st.area((3.6, -9, 4.6), (0, 0, 2), 4.5, 420, (1, 0.86, 0.70))
    mirrored.visible_diffuse = False
    st.camera((-2.6, -8.6, 1.35), (-0.05, 0, 1.70), 51)


def bottle(fixed):
    """Packaging: raised gold letters on a bottle of rose water, in Kurdish."""
    st.start(384)
    chance = random.Random(7)
    stone = st.material("Stone", (0.74, 0.66, 0.54), 0.6, grain=0.12, scale=3, bump=0.10)
    gold = st.material("Gold", (1.0, 0.70, 0.30), 0.22, metallic=1, uneven=0.05)
    st.box((30, 30, 0.2), (0, 6, -0.6), stone, 0)
    st.box((30, 0.2, 20), (0, 7, 9), st.material("Backdrop", (0.70, 0.60, 0.46), 0.9), 0)
    st.cylinder(1.9, 0.5, (0, 0.1, -0.25), stone, bevel=0.03, vertices=128)
    st.cylinder(1.0, 1.5, (-2.35, 1.7, 0.25), stone, bevel=0.03, vertices=128)
    st.box((1.6, 0.62, 2.0), (0, 0, 1.0), st.glass("Glass", (0.98, 0.96, 0.95)), 0.1)
    st.box((1.42, 0.46, 1.8), (0, 0, 1.0), st.material("Emerald", (0.004, 0.050, 0.034), 0.16, uneven=0), 0.07)
    st.cylinder(0.21, 0.16, (0, 0, 2.07), gold, bevel=0.01, vertices=96)
    st.box((0.62, 0.5, 0.56), (0, 0, 2.42), st.material("Cap", (0.012, 0.011, 0.010), 0.38, uneven=0.05), 0.04)
    name, width = st.lettering("گوڵاو", "majallab.ttf", gold, fixed, height=0.74, depth=0.045, edge=0.006)
    name.scale = (min(1, 1.34 / width),) * 3
    name.location = (0, -0.325, 1.02)
    petal = st.material("Petal", (0.42, 0.012, 0.022), 0.5, grain=0.15, scale=5)
    for _ in range(26):
        angle, reach = chance.uniform(0, 6.28), chance.uniform(0.95, 3.4)
        x, y = reach * cos(angle), reach * sin(angle) * 0.8 - 0.2
        on_stand = x * x + (y - 0.1) ** 2 < 1.75 ** 2
        if y > 1.2 or (abs(x) < 0.95 and y < 0.45):
            continue  # Neither far behind, nor where the glass would mirror it.
        leaf = st.ball(1, (x, y, 0.03 if on_stand else -0.46), petal)
        size = chance.uniform(0.12, 0.2)
        leaf.scale = (size, size * 0.8, size * 0.16)
        leaf.rotation_euler = (chance.uniform(-0.4, 0.4), chance.uniform(-0.4, 0.4), chance.uniform(0, 6.28))
    st.area((-5, -3.5, 6.5), (0, 0, 0.8), 1.2, 950, (1, 0.92, 0.80))
    st.area((4.5, 3, 3.5), (0, 0, 1), 2.5, 160, (1, 0.85, 0.68))
    # Something bright for the gold to reflect, which does not light the rest.
    mirrored = st.area((-1.6, -7, 3.6), (0, 0, 1.1), 3.2, 420, (1, 0.90, 0.76))
    mirrored.visible_diffuse = False
    st.sky((0.75, 0.80, 0.90), 0.28)
    view = st.camera((1.1, -8.2, 1.9), (0.05, 0, 1.24), 62)
    view.data.dof.use_dof = True
    view.data.dof.focus_distance, view.data.dof.aperture_fstop = 7.95, 1.0


def exit_sign(fixed):
    """Wayfinding: a hanging airport sign with the way out in four languages."""
    st.start(256)
    frame = st.material("Frame", (0.028, 0.030, 0.034), 0.32, metallic=0.3, uneven=0.05)
    white = st.glow("White", (1, 1, 1), 1.5)
    yellow = st.glow("Yellow", (1, 0.40, 0.0), 0.75)
    ink = st.material("Ink", (0.01, 0.01, 0.01), 0.4)
    st.box((6.4, 0.32, 1.9), (0, 0, 3.6), frame, 0.03)
    for x in (-2.4, 2.4):
        st.cylinder(0.035, 2.4, (x, 0, 5.7), st.material("Rod", (0.6, 0.6, 0.6), 0.3, metallic=1))
    st.box((1.5, 0.03, 1.5), (-2.22, -0.17, 3.6), yellow, 0.01)
    st.box((0.15, 0.04, 0.95), (-2.22, -0.195, 3.55), ink, 0)
    for side in (-1, 1):
        head = st.box((0.15, 0.04, 0.62), (-2.22 + side * 0.17, -0.195, 3.87), ink, 0)
        head.rotation_euler.y = -side * 0.785
    words = (("مخرج", "DUBAI-MEDIUM.TTF", 0.42, 2.92, 4.02), ("יציאה", "seguisb.ttf", 0.31, 1.46, 4.05),
             ("خروج", "DUBAI-MEDIUM.TTF", 0.42, -0.20, 4.02),
             ("باہر جانے کا راستہ", "DUBAI-MEDIUM.TTF", 0.50, 2.92, 3.16))
    for text, font, height, right, z in words:
        word, width = st.lettering(text, font, white, fixed, height=height, depth=0.03, edge=0)
        room = 3.9 if " " in text else 1.25  # Separate letters are wider.
        word.scale = (min(1, room / width),) * 3
        width = min(width, room)
        word.location = (right - width / 2, -0.175, z)
    # The hall behind it.
    floor = st.material("Terrazzo", (0.42, 0.43, 0.45), 0.13, grain=0.1, scale=8)
    pale = st.material("Pale", (0.72, 0.74, 0.77), 0.6)
    st.box((40, 90, 0.2), (0, 38, -0.1), floor, 0)
    st.box((40, 90, 0.2), (0, 38, 7.4), pale, 0)
    lamp = st.glow("Lamp", (0.93, 0.97, 1), 9)
    for row in range(14):
        st.box((26, 0.22, 0.06), (0, 2 + row * 4.2, 7.25), lamp, 0)
        for x in (-11, 11):
            st.cylinder(0.5, 7.4, (x, 3 + row * 8.4, 3.7), pale)
    st.box((40, 0.2, 9), (0, 62, 3.7), st.glow("Daylight", (0.62, 0.80, 1), 3.2), 0)
    st.area((0, -7, 6.8), (0, 0, 3.6), 6, 260, (0.95, 0.97, 1))
    st.sky((0.7, 0.8, 0.95), 0.4)
    view = st.camera((-2.6, -10.2, 1.75), (0.1, 0, 3.45), 50)
    view.data.dof.use_dof = True
    view.data.dof.focus_distance, view.data.dof.aperture_fstop = 10.4, 0.7


def film_title(fixed):
    """Motion graphics: a film title in Urdu Nastaliq."""
    st.start(256)
    metal = st.material("Old gold", (0.90, 0.56, 0.24), 0.27, metallic=1, scale=3, uneven=0.04)
    title, width = st.lettering("داستان", "UrdTypeb.ttf", metal, fixed, height=2.5, depth=0.5, edge=0.03)
    title.scale = (min(1, 6.9 / width),) * 3
    title.rotation_euler = (0, 0, -0.22)
    title.location = (0, 0, 1.55)
    st.box((60, 60, 0.1), (0, 10, -0.05), st.material("Black water", (0.004, 0.005, 0.007), 0.09, scale=2,
                                                     bump=0.06), 0)
    chance = random.Random(11)
    ember = st.glow("Ember", (1, 0.30, 0.05), 5)
    for _ in range(130):
        st.ball(chance.uniform(0.003, 0.012), (chance.uniform(-6, 6), chance.uniform(-4.5, 6),
                                               chance.uniform(0.05, 4.4)), ember)
    st.area((-5.5, 4, 5), (0, 0, 1.5), 2.2, 1500, (1, 0.50, 0.20))
    st.area((6, 3, 3), (0, 0, 1.4), 1.6, 800, (0.30, 0.52, 1))
    st.area((-3.5, -7.5, 5.5), (0, 0, 1.6), 5, 900, (1, 0.84, 0.66), 3)
    st.area((5, -8, 2), (0, 0, 1.6), 1.2, 160, (0.45, 0.62, 1), 4)
    st.sky((0.010, 0.014, 0.024), 1)
    view = st.camera((-0.6, -11, 1.1), (0, 0, 1.55), 50)
    view.data.dof.use_dof = True
    view.data.dof.focus_distance, view.data.dof.aperture_fstop = 10.8, 0.9


class Specimens:
    """One word of a language: gold on an emerald panel, or bare grey when Blender works alone."""

    def __init__(self):
        st.start(128)
        self.panel = st.box((40, 0.2, 20), (0, 0.1, 0), None, 0)
        # Letters and panel without the add-on, and with it.
        self.looks = {
            False: (st.material("Grey", (0.40, 0.40, 0.41), 0.75, uneven=0.05),
                    st.material("Charcoal", (0.030, 0.032, 0.036), 0.8, grain=0.06, scale=1, bump=0.04, shine=0)),
            True: (st.material("Gold", (1.0, 0.62, 0.20), 0.30, metallic=1, uneven=0.04),
                   st.material("Emerald", (0.004, 0.062, 0.042), 0.8, grain=0.06, scale=1, bump=0.04, shine=0)),
        }
        st.sun((0.45, 0.75, -0.62), 2.6, 3.0, (1, 0.93, 0.84))
        st.sky((0.75, 0.85, 1.0), 0.45)
        self.mirrored = st.area((0, 0, 0), (0, 1, 0), 1, 1, (1, 0.90, 0.74))
        self.mirrored.visible_diffuse = False
        self.washer = st.area((0, 0, 0), (0, 1, 0), 1, 1, (1, 0.93, 0.82), 1)
        self.camera = st.camera((0, -20, 0), (0, 0, 0), 90)

    def render(self, path, text, font, fixed, width, height):
        letters, panel = self.looks[fixed]
        self.panel.data.materials.clear()
        self.panel.data.materials.append(panel)
        word, wide = st.lettering(text, font, letters, fixed, height=1, depth=0.07, edge=0.010)
        word.location = (0, -0.035, 0)
        # Fill the picture: 86 % of its width or 70 % of its height.
        view = max(wide / 0.86, width / height / 0.70)
        distance = view * self.camera.data.lens / self.camera.data.sensor_width
        self.camera.location.y = -distance
        # Something bright for the gold to reflect, fading across the word.
        self.mirrored.location = (-0.22 * distance, -distance, 0.10 * distance)
        self.mirrored.rotation_euler = (1.47, 0, -0.216)
        self.mirrored.data.size = 0.42 * distance
        self.mirrored.data.energy = 2.5 * distance ** 2
        # A soft pool of light from above, so that the panel is not one flat colour.
        tall = view * height / width
        self.washer.location = (0, -0.7 * tall, 0.95 * tall)
        self.washer.rotation_euler = (0.75, 0, 0)
        self.washer.data.size, self.washer.data.size_y = 1.5 * tall, 0.1 * tall
        self.washer.data.energy = 16 * tall ** 2
        st.render(path, width, height)
        st.discard(word)
