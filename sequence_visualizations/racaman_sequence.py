import colorsys
import math
import pygame

window_width, window_height = 1200, 700
fps = 60
num_sequence_steps = 100
background_color = (12, 14, 20)
number_line_color = (40, 45, 60)

initial_arc_draw_speed = 0.06
arc_draw_speed_acceleration = 0.0015

camera_movement_speed = 0.06
camera_zoom_speed = 0.06

pygame.init()
screen = pygame.display.set_mode((window_width, window_height))
pygame.display.set_caption("Recaman Sequence Visualization")
clock = pygame.time.Clock()

def generate_racaman_sequence(num_steps):
    sequence = [0]
    visited = {0}
    for step in range(1, num_steps):
        last_number = sequence[-1]
        backward_step = last_number - step
        if backward_step > 0 and backward_step not in visited:
            next_number = backward_step
        else:
            next_number = last_number + step
        sequence.append(next_number)
        visited.add(next_number)
    return sequence 



def get_line_color(current_step, total_steps):
    t = (current_step - 1) / max(1, total_steps - 1)
    # initial blue (60, 221, 255), through purple, to red
    start_hue = 190.5 / 360
    hue = start_hue + (1 - start_hue) * t
    red, green, blue = colorsys.hsv_to_rgb(hue, 0.765, 1)
    return (int(red * 255), int(green * 255), int(blue * 255))

def world_to_screen_x(world_x, cam_x, zoom):
    return window_width / 2 + (world_x - cam_x) * zoom


def draw_racaman_sequence_arc(
    surface, p1, p2, is_top_arc, progress, cam_x, zoom, color, width=5
):
    if progress <= 0:
        return

    span = p2 - p1
    if span == 0:
        return

    # pygame.draw.arc stops short of one endpoint once the stroke is thicker
    # than a pixel, so neighboring semicircles miss each other. Sample the
    # semicircle ourselves and pin both ends to the sequence points.
    radius_world = abs(span) / 2
    center_world = (p1 + p2) / 2
    radius_px = radius_world * zoom
    if radius_px < 0.5:
        return

    # angle 0 is the right endpoint and pi is the left. Positive sine is above the line.
    if span > 0:
        start_angle = math.pi
        end_angle = 0.0 if is_top_arc else 2.0 * math.pi
    else:
        start_angle = 0.0 if is_top_arc else 2.0 * math.pi
        end_angle = math.pi

    sweep = (end_angle - start_angle) * min(progress, 1.0)
    steps = max(2, int(radius_px * abs(sweep) / 2))
    axis_y = window_height / 2
    points = []
    for step in range(steps + 1):
        theta = start_angle + sweep * (step / steps)
        world_x = center_world + radius_world * math.cos(theta)
        screen_x = world_to_screen_x(world_x, cam_x, zoom)
        screen_y = axis_y - radius_px * math.sin(theta)
        points.append((screen_x, screen_y))

    points[0] = (world_to_screen_x(p1, cam_x, zoom), axis_y)
    if progress >= 1:
        points[-1] = (world_to_screen_x(p2, cam_x, zoom), axis_y)

    pygame.draw.lines(surface, color, False, points, max(1, int(width)))


sequence = generate_racaman_sequence(num_sequence_steps)
current_step = 1
arc_progress = 0.0
max_val_seen = 1.0
max_jump_seen = 1.0


cam_x = 0.0
zoom = 40.0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # update animation for the current arc
    # this arc will be drawn over time, this code handles
    # updating it's progress
    if current_step < len(sequence):
        speed = initial_arc_draw_speed + (current_step * arc_draw_speed_acceleration)
        arc_progress += min(speed, 0.25)

        p1 = sequence[current_step -1]
        p2 = sequence[current_step]
        max_val_seen = max(max_val_seen, p1, p2)
        max_jump_seen = max(max_jump_seen, abs(p2 - p1))

        # if we've drawn the full arc move onto the next one
        if arc_progress >= 1.0:
            arc_progress = 0.0
            current_step += 1

    
    # handle the camera positioning and zoom
    # as the sequence grows we want to reposition the camera to keep it in view
    # and do so smoothly
    # semicircles are only as tall as the largest jump, while the number line
    # runs out to the largest value. Fit whichever of those spans is tighter
    # into 95% of the window, with the axis kept at the vertical center.
    frame = 0.95
    target_zoom_x = (window_width * frame) / max(1.0, max_val_seen)
    target_zoom_y = (window_height * frame) / max(1.0, max_jump_seen)
    target_zoom = min(target_zoom_x, target_zoom_y)
    target_cam_x = max_val_seen / 2.0
    # reposition camera and zoom
    zoom += (target_zoom - zoom) * camera_zoom_speed
    cam_x += (target_cam_x - cam_x) * camera_movement_speed

    # scale the arc line with the zoom
    scaled_arc_width = max(1, min(5, int(zoom*0.12)))

    # render 
    screen.fill(background_color)

    # draw the central number line
    axis_y = int(window_height / 2)
    pygame.draw.line(screen, number_line_color, (0, axis_y), (window_width, axis_y), 1)
    
    # draw completed arcs 
    for i in range(1, current_step):
        draw_racaman_sequence_arc(
            screen,
            sequence[i -1],
            sequence[i],
            is_top_arc=(i % 2 ==1),
            progress=1,
            cam_x=cam_x,
            zoom=zoom,
            color=get_line_color(i, num_sequence_steps),
            width=scaled_arc_width
        )
    
    # draw in progress arc, slightly thicker and white so it's easy to see
    if current_step < len(sequence):
        draw_racaman_sequence_arc(
            screen,
            sequence[current_step -1],
            sequence[current_step],
            is_top_arc=(current_step % 2 ==1),
            progress=arc_progress,
            cam_x=cam_x,
            zoom=zoom,
            color=(255, 255, 255),
            width=scaled_arc_width*2
        )


    pygame.display.flip()
    clock.tick(fps)

pygame.quit()