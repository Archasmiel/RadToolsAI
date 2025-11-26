from abc import ABC, abstractmethod
from argparse import ArgumentError
from typing import Literal

from fpdf import FPDF


class Element(ABC):

    def __init__(self, x=0, y=0, w: float = -1, h: float = -1):
        self.parent = None
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def set_parent(self, parent):
        self.parent = parent.parent

    @abstractmethod
    def draw(self, file: FPDF):
        pass

    def get_position(self):
        return self.x, self.y

    def get_global_position(self):
        if self.parent is None:
            return self.x, self.y
        else:
            pos = self.parent.get_global_position()
            return pos[0] + self.x, pos[1] + self.y

    def get_global_x(self):
        if self.parent is None:
            return self.x
        else:
            return self.parent.get_global_x() + self.x

    def get_global_y(self):
        if self.parent is None:
            return self.y
        else:
            return self.parent.get_global_y() + self.y


class Image(Element):

    def __init__(self, x=0, y=0, w: float = -1, h: float = -1, image=None):
        super().__init__(x, y, w, h)
        self.image = image

    def draw(self, file: FPDF):
        if file is None:
            raise ValueError("No FPDF object provided")
        if self.image is None:
            raise ValueError("No image object provided")

        x = self.get_global_x()
        y = self.get_global_y()
        if self.w == -1 and self.h == -1:
            raise ValueError("No size provided")
        elif self.w == -1:
            file.image(self.image, x, y, h=self.h)
        elif self.h == -1:
            file.image(self.image, x, y, w=self.w)
        else:
            file.image(self.image, x, y, w=self.w, h=self.h)


class Text(Element):

    def __init__(self, x=0, y=0, text='', family='Arial', style: Literal["", "B", "I", "U", "BU", "UB", "BI", "IB", "IU", "UI", "BIU", "BUI", "IBU", "IUB", "UBI", "UIB"]='', size=14):
        super().__init__(x, y, -1, -1)
        self.text = text
        self.family = family
        self.style = style
        self.size = size

    def draw(self, file: FPDF):
        if file is None:
            raise ArgumentError("No FPDF object provided")
        if self.text is None:
            raise ValueError("No text provided")
        file.set_font(self.family, self.style, self.size)
        file.text(self.get_global_x(), self.get_global_y(), self.text)


class Drawer:

    def __init__(self, save_path: str = 'file.pdf'):
        self.children = []
        self.file = FPDF()
        self.save_path = save_path

    def add_page(self):
        self.file.add_page()

    def add(self, child: Element):
        self.children.append(child)

    def save(self):
        for child in self.children:
            child.draw(self.file)
        self.file.output(self.save_path)


if __name__ == '__main__':
    static_folder = 'static/img'
    fpdf = Drawer()
    A4 = fpdf.file.w, fpdf.file.h
    fpdf.add_page()
    fpdf.add(Image(0, 0, w=A4[0], image=f'{static_folder}/header.png'))
    fpdf.add(Text(50, 15, 'Hello World!'))
    fpdf.save()
