import pygame

from .constants import (
    COLOR_BADGE,
    COLOR_BUTTON,
    COLOR_BUTTON_ACTIVE,
    COLOR_BUTTON_BORDER,
    COLOR_BUTTON_HOVER,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    COLOR_TEXT,
    COLOR_TEXT_SOFT,
)


class Button:
    def __init__(self, rect: pygame.Rect, label: str) -> None:
        self.rect = rect
        self.label = label
        self.active = False
        self.hovered = False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        bg = COLOR_BUTTON_ACTIVE if self.active else COLOR_BUTTON
        if self.hovered:
            bg = COLOR_BUTTON_HOVER if not self.active else COLOR_BUTTON_ACTIVE
        pygame.draw.rect(surface, bg, self.rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_BUTTON_BORDER, self.rect, width=1, border_radius=10)
        text = font.render(self.label, True, COLOR_TEXT)
        surface.blit(text, text.get_rect(center=self.rect.center))

    def handle(self, mouse_pos: tuple[int, int], mouse_up: bool) -> bool:
        self.hovered = self.rect.collidepoint(mouse_pos)
        return self.hovered and mouse_up


def draw_panel(surface: pygame.Surface, rect: pygame.Rect) -> None:
    pygame.draw.rect(surface, COLOR_PANEL, rect, border_radius=16)
    pygame.draw.rect(surface, COLOR_PANEL_BORDER, rect, width=1, border_radius=16)


def draw_label(surface: pygame.Surface, font: pygame.font.Font, text: str, pos: tuple[int, int]) -> None:
    label = font.render(text, True, COLOR_TEXT)
    surface.blit(label, pos)


def draw_soft(surface: pygame.Surface, font: pygame.font.Font, text: str, pos: tuple[int, int]) -> None:
    label = font.render(text, True, COLOR_TEXT_SOFT)
    surface.blit(label, pos)


def draw_badge(surface: pygame.Surface, rect: pygame.Rect, text: str, font: pygame.font.Font) -> None:
    pygame.draw.rect(surface, COLOR_BADGE, rect, border_radius=12)
    label = font.render(text, True, (255, 255, 255))
    surface.blit(label, label.get_rect(center=rect.center))


class Slider:
    def __init__(self, rect: pygame.Rect, min_value: int, max_value: int, value: int) -> None:
        self.rect = rect
        self.min_value = min_value
        self.max_value = max_value
        self.value = value
        self.dragging = False

    def handle(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self._set_from_pos(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_pos(event.pos[0])

    def _set_from_pos(self, x: int) -> None:
        ratio = (x - self.rect.left) / max(1, self.rect.width)
        ratio = max(0.0, min(1.0, ratio))
        value = self.min_value + ratio * (self.max_value - self.min_value)
        self.value = int(round(value))

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(surface, COLOR_BUTTON_BORDER, self.rect, width=1, border_radius=10)
        track = self.rect.inflate(-8, -14)
        track.centery = self.rect.centery
        pygame.draw.rect(surface, COLOR_BUTTON, track, border_radius=8)
        ratio = (self.value - self.min_value) / max(1, self.max_value - self.min_value)
        knob_x = int(track.left + ratio * track.width)
        knob = pygame.Rect(0, 0, 14, 22)
        knob.center = (knob_x, track.centery)
        pygame.draw.rect(surface, COLOR_BUTTON_ACTIVE, knob, border_radius=6)
        label = font.render(f"Speed: {self.value}", True, COLOR_TEXT)
        surface.blit(label, (self.rect.left, self.rect.top - 22))
