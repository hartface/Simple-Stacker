import math
import bpy
import gpu

from . import utils


AXIS_KEYS = {'X': 0, 'Y': 1, 'Z': 2}
OFFSET_STEP = 0.1
ANGLE_STEP = math.radians(5)


class OS_OT_stacker(bpy.types.Operator):
    bl_idname = "os.stacker"
    bl_label = "Stacker Tool"
    bl_options = {'REGISTER', 'UNDO'}

    stack_size: bpy.props.IntProperty(name="Stack Size", default=1, min=1, max=200)
    stack_direction: bpy.props.EnumProperty(name="Direction", items=utils.DIRECTION_ITEMS, default='FRONT')

    dir_x: bpy.props.FloatProperty(name="X", default=0, soft_min=-10, soft_max=10, subtype='DISTANCE')
    dir_y: bpy.props.FloatProperty(name="Y", default=0, soft_min=-10, soft_max=10, subtype='DISTANCE')
    dir_z: bpy.props.FloatProperty(name="Z", default=0, soft_min=-10, soft_max=10, subtype='DISTANCE')

    ang_x: bpy.props.FloatProperty(name="X", default=0, soft_min=-math.pi, soft_max=math.pi, subtype='ANGLE')
    ang_y: bpy.props.FloatProperty(name="Y", default=0, soft_min=-math.pi, soft_max=math.pi, subtype='ANGLE')
    ang_z: bpy.props.FloatProperty(name="Z", default=0, soft_min=-math.pi, soft_max=math.pi, subtype='ANGLE')

    opacity: bpy.props.FloatProperty(name="Opacity", default=0.35, min=0.05, max=1.0, subtype='FACTOR')

    running = False

    @classmethod
    def poll(cls, context):
        return not cls.running and bool(utils.stack_targets(context))

    def invoke(self, context, event):
        if context.area is None or context.area.type != 'VIEW_3D':
            self.report({'WARNING'}, "Run this from a 3D View")
            return {'CANCELLED'}

        self._area = context.area
        self._shader = gpu.shader.from_builtin('UNIFORM_COLOR')
        self._batches = {}
        self.sync_batches(context)
        self._handle = bpy.types.SpaceView3D.draw_handler_add(self.draw_ghosts, (), 'WINDOW', 'POST_VIEW')

        OS_OT_stacker.running = True
        context.window_manager.modal_handler_add(self)
        self.update_preview(context)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        self.sync_batches(context)

        if not utils.mouse_over_viewport(context, event):
            return {'PASS_THROUGH'}

        pressed = event.value == 'PRESS'

        if event.type in {'ESC', 'RIGHTMOUSE'} and pressed:
            self.cleanup(context)
            return {'CANCELLED'}

        if event.type in {'RET', 'NUMPAD_ENTER'} and pressed:
            self.cleanup(context)
            return self.execute(context)

        if event.ctrl and event.type in {'WHEELUPMOUSE', 'WHEELDOWNMOUSE'}:
            self.stack_size += 1 if event.type == 'WHEELUPMOUSE' else -1
        elif event.ctrl and event.type == 'Z':
            return {'RUNNING_MODAL'}
        elif event.type in AXIS_KEYS and not event.ctrl:
            if pressed:
                self.nudge(AXIS_KEYS[event.type], event.alt, -1 if event.shift else 1)
        elif event.type == 'TAB':
            if pressed:
                keys = list(utils.DIRECTIONS)
                index = keys.index(self.stack_direction)
                self.stack_direction = keys[(index + 1) % len(keys)]
        else:
            return {'PASS_THROUGH'}

        self.update_preview(context)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        targets = utils.stack_targets(context)
        if not targets:
            self.report({'WARNING'}, "Select a mesh in Object Mode")
            return {'CANCELLED'}

        for obj in targets:
            for matrix in self.matrices(obj):
                copy = obj.copy() 
                copy.parent = None
                copy.animation_data_clear()
                copy.constraints.clear()
                for collection in obj.users_collection:
                    collection.objects.link(copy)
                copy.matrix_world = matrix
                copy.select_set(False)
        return {'FINISHED'}

    def cancel(self, context):
        self.cleanup(context)

    def draw(self, context):
        layout = self.layout

        layout.label(text='Offset')
        layout.prop(self, "dir_x", slider=True)
        layout.prop(self, "dir_y", slider=True)
        layout.prop(self, "dir_z", slider=True)
        layout.separator(type='LINE')

        layout.label(text='Angle')
        layout.prop(self, "ang_x", slider=True)
        layout.prop(self, "ang_y", slider=True)
        layout.prop(self, "ang_z", slider=True)
        layout.separator(type='LINE')

        layout.label(text='Settings')
        layout.prop(self, "stack_size")
        layout.prop(self, "stack_direction")

    def matrices(self, obj):
        return utils.stack_matrices(
            obj,
            self.stack_size,
            self.stack_direction,
            (self.dir_x, self.dir_y, self.dir_z),
            (self.ang_x, self.ang_y, self.ang_z),
        )

    def nudge(self, axis, rotate, sign):
        name = ("ang_" if rotate else "dir_") + "xyz"[axis]
        step = ANGLE_STEP if rotate else OFFSET_STEP
        setattr(self, name, getattr(self, name) + sign * step)

    def update_preview(self, context):
        angles = ", ".join(f"{math.degrees(a):.0f}" for a in (self.ang_x, self.ang_y, self.ang_z))
        self._area.header_text_set(
            f"Size {self.stack_size} (Ctrl+Wheel) | {self.stack_direction} (Tab) | "
            f"Offset {self.dir_x:.1f}, {self.dir_y:.1f}, {self.dir_z:.1f} (X/Y/Z) | "
            f"Angle {angles} (Alt+X/Y/Z) | Shift reverses | Enter place | Esc cancel")
        utils.redraw_views(context)

    def cleanup(self, context):
        if getattr(self, "_handle", None) is not None:
            bpy.types.SpaceView3D.draw_handler_remove(self._handle, 'WINDOW')
            self._handle = None

        if getattr(self, "_area", None) is not None:
            self._area.header_text_set(None)
            self._area = None

        OS_OT_stacker.running = False
        utils.redraw_views(context)

    def sync_batches(self, context):
        targets = utils.stack_targets(context)
        current_names = {obj.name for obj in targets}

        for name in list(self._batches):
            if name not in current_names:
                del self._batches[name]

        for obj in targets:
            if obj.name not in self._batches:
                self._batches[obj.name] = utils.build_batch(context, obj, self._shader)

        utils.redraw_views(context)

    def draw_ghosts(self):
        gpu.state.blend_set('ALPHA')
        gpu.state.depth_test_set('LESS_EQUAL')
        gpu.state.depth_mask_set(False)

        self._shader.bind()
        self._shader.uniform_float("color", (0.2, 0.7, 1.0, self.opacity))

        for name, batch in self._batches.items():
            obj = bpy.data.objects.get(name)

            if obj is None or batch is None:
                continue

            for matrix in self.matrices(obj):
                with gpu.matrix.push_pop():
                    gpu.matrix.multiply_matrix(matrix)
                    batch.draw(self._shader)

        gpu.state.depth_mask_set(True)
        gpu.state.depth_test_set('NONE')
        gpu.state.blend_set('NONE')
