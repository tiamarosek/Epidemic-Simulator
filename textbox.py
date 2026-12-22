import pygame as pg
import constants as con

class TextBox:
    def __init__(self, x, y, width, height):
        self.rect = pg.Rect(x+100, y, width, height) #rectangle to type into
        self.colour_inactive = pg.Color(con.LIGHT_BLUE) #colour state
        self.colour_active = pg.Color(con.RED) #colour state
        self.colour = self.colour_inactive #initial state of colour
        self.text = "" #initial user text
        self.active = False #current state
        self.error_message = "" #validate input
        self.font = con.FONT_MEDIUM #medium size
        self.error_font = con.FONT_MEDIUM

    def handle_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
            else:
                self.active = False

            self.colour = self.colour_active if self.active else self.colour_inactive

        if event.type == pg.KEYDOWN and self.active:
            if event.key == pg.K_RETURN:
                self.validate_input()
            elif event.key == pg.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += event.unicode

    def validate_input(self):
        # Strip spaces so "   " doesn't count as valid
        if self.text.strip() == "":
            self.error_message = "Input cannot be empty."
        else:
            print("Valid input:", self.text)
            self.error_message = ""
            #self.text = ""  # Clear only if valid

    def draw(self, surface):
        #create pygame surface
        txt_surface = self.font.render(self.text, True, con.BLACK)
        #display surface
        surface.blit(txt_surface, (self.rect.x + 25, self.rect.y + 5))
        #draw rectangle and label, then display
        pg.draw.rect(surface, self.colour, self.rect, 2)
        label = self.font.render('enter name of virus:', True, (con.BLACK))
        surface.blit(label, (self.rect.x, self.rect.y - 60))

        # Draw error message if exists
        if self.error_message:
            error_surface = self.error_font.render(self.error_message, True, (con.RED))
            surface.blit(error_surface, (self.rect.x, self.rect.y - 30))


#textbox = TextBox(200, 250, 400, 50)

# running = True
# while running:
#     screen.fill((255, 255, 255))
#
#     for event in pg.event.get():
#         if event.type == pg.QUIT:
#             running = False
#
#         textbox.handle_event(event)
#
#     textbox.draw(screen)
#
#     pg.display.flip()
#     clock.tick(60)
#
# pg.quit()