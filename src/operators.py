import bpy

directions = [
    ("Front", "Front", "Front direction")
]


class OS_OT_stacker(bpy.types.Operator):
    bl_idname = "os.stacker"
    bl_label = "Stacker Tool"
    bl_options = {'REGISTER', 'UNDO'}

    stack_size: bpy.props.IntProperty(name="Stack Size", default=1, min=1)
    stack_direction: bpy.props.EnumProperty(name="Direction", items=directions, default="Front")
    
    dir_x: bpy.props.FloatProperty(name="X", default=0)
    dir_y: bpy.props.FloatProperty(name="Y", default=0)
    dir_z: bpy.props.FloatProperty(name="Z", default=0)

    ang_x: bpy.props.FloatProperty(name="X", default=0)
    ang_y: bpy.props.FloatProperty(name="Y", default=0)
    ang_z: bpy.props.FloatProperty(name="Z", default=0)

    def invoke(self, context, event):
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}


    def modal(self, context, event):
        if event.type == 'LEFTMOUSE':
            print("Scrolled up ")
            return {'FINISHED'}

        return {'RUNNING_MODAL'}


    def execute(self, context):
        return {'FINISHED'}


    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        layout.label(text='Offset')
        layout.prop(self, "dir_x", slider=True)
        layout.prop(self, "dir_y", slider=True)
        layout.prop(self, "dir_z", slider=True)
        layout.separator(type='LINE')

        layout.label(text='Settings')
        layout.prop(self, "stack_size")
        layout.prop(self, "stack_direction")
