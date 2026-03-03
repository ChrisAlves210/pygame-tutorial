"""Pygame sprite example with moving apples, strawberries, player, bombs, and a scoreboard.

Demonstrates:
- GameObject class that owns an image Surface and x/y position
- Apple subclass moving vertically and recycling in lanes
- Strawberry subclass moving horizontally and recycling in lanes
- Player moving between lane intersections via keyboard
- Bombs moving in four directions
- Fixed frame rate using pygame.time.Clock and sprite Groups
"""

import pygame
from random import randint, choice

from ScoreBoard import ScoreBoard


# Initialize pygame
pygame.init()
pygame.font.init()

# Configure the screen
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 500
screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
pygame.display.set_caption("Fruit Lanes")

# Lane positions used by apples, strawberries, player, and bombs
lanes = [93, 218, 343]

# Global speed multiplier to make the game faster over time
SPEED_MULTIPLIER = 1.0

# Get the clock (for a consistent frame rate)
clock = pygame.time.Clock()


class GameObject(pygame.sprite.Sprite):
    """Base game object that owns a Surface and a position."""

    def __init__(self, x, y, image):
        super(GameObject, self).__init__()
        self.surf = pygame.image.load(image)
        self.x = x
        self.y = y
        # Default velocities; subclasses can override
        self.dx = 0
        self.dy = 0
        # Rectangle used for collision detection
        self.rect = self.surf.get_rect()

    def render(self, screen):
        # Keep rect position in sync with x and y
        self.rect.x = self.x
        self.rect.y = self.y
        screen.blit(self.surf, (self.x, self.y))

    def move(self):
        # Default movement: apply velocity to position
        self.x += self.dx
        self.y += self.dy


class Apple(GameObject):
    """Apple that falls down the screen and then resets above the top."""

    def __init__(self):
        # Start with a dummy position; reset() will set the real one
        super(Apple, self).__init__(0, 0, "apple.png")
        self.dx = 0
        self.dy = 0
        self.direction = "down"
        self.reset()

    def move(self):
        # Use base movement, then apply Apple-specific behavior
        super().move()

        # If the apple has moved off the screen, recycle it
        if self.y > SCREEN_HEIGHT or self.y < -64:
            self.reset()

    def reset(self):
        # Choose lane and vertical direction (up or down)
        self.x = choice(lanes)
        self.direction = choice(["up", "down"])
        speed = ((randint(0, 200) / 100) + 1) * SPEED_MULTIPLIER  # 1.0 to 3.0 scaled

        if self.direction == "down":
            self.y = -64  # start above the top edge
            self.dy = speed
        else:  # "up"
            self.y = SCREEN_HEIGHT + 64  # start below the bottom edge
            self.dy = -speed


class Strawberry(GameObject):
    """Strawberry that moves horizontally across the screen and resets."""

    def __init__(self):
        # Start with a dummy position; reset() will set the real one
        super(Strawberry, self).__init__(0, 0, "strawberry.png")
        self.dx = 0
        self.dy = 0
        self.direction = "right"
        self.reset()

    def move(self):
        # Use base movement, then apply Strawberry-specific behavior
        super().move()

        # If the strawberry has moved off the screen, recycle it
        if self.x > SCREEN_WIDTH or self.x < -64:
            self.reset()

    def reset(self):
        # Choose lane and horizontal direction (left or right)
        self.y = choice(lanes)
        self.direction = choice(["left", "right"])
        speed = ((randint(0, 200) / 100) + 1) * SPEED_MULTIPLIER  # 1.0 to 3.0 scaled

        if self.direction == "right":
            self.x = -64  # start off the left edge
            self.dx = speed
        else:  # "left"
            self.x = SCREEN_WIDTH + 64  # start off the right edge
            self.dx = -speed


class Bomb(GameObject):
    """Bomb that moves in one of four directions and recycles."""

    def __init__(self):
        super(Bomb, self).__init__(0, 0, "bomb.png")
        self.dx = 0
        self.dy = 0
        self.direction = "down"
        self.reset()

    def move(self):
        # Use base movement, then apply Bomb-specific behavior
        super().move()

        # Reset when fully off screen
        if (
            self.y > SCREEN_HEIGHT + 64
            or self.y < -64
            or self.x > SCREEN_WIDTH + 64
            or self.x < -64
        ):
            self.reset()

    def reset(self):
        # Choose a direction and align to lanes accordingly
        self.direction = choice(["up", "down", "left", "right"])
        speed = ((randint(50, 250) / 100) + 1) * SPEED_MULTIPLIER  # ~1.5 to 3.5 scaled

        if self.direction == "down":
            self.x = choice(lanes)
            self.y = -64
            self.dx = 0
            self.dy = speed
        elif self.direction == "up":
            self.x = choice(lanes)
            self.y = SCREEN_HEIGHT + 64
            self.dx = 0
            self.dy = -speed
        elif self.direction == "right":
            self.x = -64
            self.y = choice(lanes)
            self.dx = speed
            self.dy = 0
        else:  # "left"
            self.x = SCREEN_WIDTH + 64
            self.y = choice(lanes)
            self.dx = -speed
            self.dy = 0


class Cloud(pygame.sprite.Sprite):
    """Simple cloud sprite that drifts across the background."""

    def __init__(self, x, y, speed):
        super(Cloud, self).__init__()
        self.x = x
        self.y = y
        self.dx = speed
        self.dy = 0

        # Create a small cloud shape using overlapping circles on a transparent surface
        self.surf = pygame.Surface((80, 40), pygame.SRCALPHA)
        pygame.draw.circle(self.surf, (255, 255, 255), (20, 25), 15)
        pygame.draw.circle(self.surf, (255, 255, 255), (35, 20), 18)
        pygame.draw.circle(self.surf, (255, 255, 255), (50, 25), 15)
        pygame.draw.ellipse(self.surf, (255, 255, 255), (15, 20, 40, 20))

        self.rect = self.surf.get_rect()

    def move(self):
        self.x += self.dx

        # When cloud moves off the right side, wrap around with a new height
        if self.x > SCREEN_WIDTH + self.rect.width:
            self.x = -self.rect.width
            self.y = randint(20, SCREEN_HEIGHT - 200)

    def render(self, screen):
        self.rect.x = self.x
        self.rect.y = self.y
        screen.blit(self.surf, (self.x, self.y))


class Player(GameObject):
    """Player controlled by arrow keys, easing toward lane intersections."""

    def __init__(self):
        super(Player, self).__init__(0, 0, "player.png")
        self.dx = 0
        self.dy = 0
        # Lane indices (center lane by default)
        self.pos_x = 1
        self.pos_y = 1
        self.reset()

    def left(self):
        if self.pos_x > 0:
            self.pos_x -= 1
        self.update_dx_dy()

    def right(self):
        if self.pos_x < len(lanes) - 1:
            self.pos_x += 1
        self.update_dx_dy()

    def up(self):
        if self.pos_y > 0:
            self.pos_y -= 1
        self.update_dx_dy()

    def down(self):
        if self.pos_y < len(lanes) - 1:
            self.pos_y += 1
        self.update_dx_dy()

    def move(self):
        # Ease 25% of the way toward the target each frame
        self.x -= (self.x - self.dx) * 0.25
        self.y -= (self.y - self.dy) * 0.25

    def reset(self):
        # Start in the center intersection of the three lanes
        self.pos_x = 1
        self.pos_y = 1
        self.update_dx_dy()
        self.x = self.dx
        self.y = self.dy

    def update_dx_dy(self):
        self.dx = lanes[self.pos_x]
        self.dy = lanes[self.pos_y]


# Create instances
apple = Apple()
strawberry = Strawberry()
player = Player()
bomb = Bomb()
# Start the bomb in a clearly visible position on screen
bomb.x = 400
bomb.y = 350
scoreboard = ScoreBoard(30, 30, 0)

cloud1 = Cloud(-60, 80, 0.4)
cloud2 = Cloud(150, 200, 0.3)
cloud3 = Cloud(300, 320, 0.35)

# Make a group and add all sprites
all_sprites = pygame.sprite.Group()
all_sprites.add(cloud1)
all_sprites.add(cloud2)
all_sprites.add(cloud3)
all_sprites.add(player)
all_sprites.add(apple)
all_sprites.add(strawberry)
all_sprites.add(bomb)
all_sprites.add(scoreboard)

# Group containing only fruit sprites
fruit_sprites = pygame.sprite.Group()
fruit_sprites.add(apple)
fruit_sprites.add(strawberry)


# Main game loop
running = True
while running:
    # Look at events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Check for keyboard input
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_LEFT:
                player.left()
            elif event.key == pygame.K_RIGHT:
                player.right()
            elif event.key == pygame.K_UP:
                player.up()
            elif event.key == pygame.K_DOWN:
                player.down()

    # Clear the screen with a sky-blue background
    screen.fill((173, 216, 230))

    # Move and render Sprites from the group (polymorphism)
    for entity in all_sprites:
        entity.move()
        entity.render(screen)

    # Check collisions between player and fruit
    fruit = pygame.sprite.spritecollideany(player, fruit_sprites)
    if fruit:
        # Award points and reset the fruit that was collected
        scoreboard.update(200)
        fruit.reset()

        # Increase overall game speed each time a fruit is collected
        SPEED_MULTIPLIER += 0.2

        # Nudge current velocities so active objects also speed up
        for obj in (apple, strawberry, bomb):
            if obj.dx > 0:
                obj.dx *= 1.1
            elif obj.dx < 0:
                obj.dx *= 1.1
            if obj.dy > 0:
                obj.dy *= 1.1
            elif obj.dy < 0:
                obj.dy *= 1.1

    # Check collision player and bomb
    if pygame.sprite.collide_rect(player, bomb):
        # Reset the whole game state: fruits, bomb, player, speed, and score
        apple.reset()
        strawberry.reset()
        bomb.reset()
        player.reset()
        scoreboard.reset()
        SPEED_MULTIPLIER = 1.0

    # Update the window
    pygame.display.flip()

    # Tick the clock to cap the frame rate (60 FPS)
    clock.tick(60)


# Quit pygame when the loop ends
pygame.quit()
