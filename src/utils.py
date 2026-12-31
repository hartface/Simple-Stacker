from gpu_extras.batch import batch_for_shader
from mathutils import Euler, Matrix, Vector


# Identifier: (label, local axis index, sign). Blender's front is -Y.
DIRECTIONS = {
    'FRONT': ("Front", 1, -1),
    'BACK': ("Back", 1, 1),
    'RIGHT': ("Right", 0, 1),
    'LEFT': ("Left", 0, -1),
    'UP': ("Up", 2, 1),
    'DOWN': ("Down", 2, -1),
}
DIRECTION_ITEMS = [(key, value[0], "") for key, value in DIRECTIONS.items()]


def redraw_views(context):
    for window in context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def stack_targets(context):
    if context.mode != 'OBJECT':
        return []
    return [obj for obj in context.selected_objects if obj.type == 'MESH']


def stack_matrices(obj, size, direction, offset, angle):
    """World matrix of every copy. The preview and the placement both use this."""
    location, rotation, scale = obj.matrix_world.decompose()
    _, axis, sign = DIRECTIONS[direction]

    # Size of the object along the stacking axis, so copies sit flush
    values = [corner[axis] for corner in obj.bound_box]
    length = (max(values) - min(values)) * abs(scale[axis])

    step = Vector(offset)
    step[axis] += sign * length
    turn = Euler(angle).to_matrix().to_4x4()

    # Each copy is relative to the previous one, so angles curve the stack
    frame = Matrix.LocRotScale(location, rotation, None)
    scale_matrix = Matrix.Diagonal(scale).to_4x4()

    matrices = []
    for _ in range(size):
        frame = frame @ Matrix.Translation(step) @ turn
        matrices.append(frame @ scale_matrix)
    return matrices


def build_batch(context, obj, shader):
    evaluated = obj.evaluated_get(context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    mesh.calc_loop_triangles()
    coords = [vertex.co.copy() for vertex in mesh.vertices]
    triangles = [tuple(tri.vertices) for tri in mesh.loop_triangles]
    evaluated.to_mesh_clear()
    if not triangles:
        return None
    return batch_for_shader(shader, 'TRIS', {"pos": coords}, indices=triangles)


def mouse_over_viewport(context, event):
    x, y = event.mouse_x, event.mouse_y

    def inside(box):
        return box.x <= x < box.x + box.width and box.y <= y < box.y + box.height

    for area in context.window.screen.areas:
        if area.type == 'VIEW_3D' and inside(area):
            # The sidebar and toolbar overlap the viewport, so exclude them
            return not any(
                region.type != 'WINDOW' and region.width > 1 and inside(region)
                for region in area.regions)
    return False
