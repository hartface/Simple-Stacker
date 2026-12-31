import bpy
from . import operators


addon_keymaps = []


def register():   
    bpy.utils.register_class(operators.OS_PG_stacker_settings)
    bpy.types.WindowManager.os_stacker_settings = bpy.props.PointerProperty(type=operators.OS_PG_stacker_settings)

    bpy.utils.register_class(operators.OS_OT_stacker)
    bpy.utils.register_class(operators.OS_PT_stacker)

    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon

    if kc:
        km = kc.keymaps.new(name='Object Mode', space_type='EMPTY')
        kmi = km.keymap_items.new(operators.OS_OT_stacker.bl_idname, type='F', value='PRESS', shift=True, ctrl=True)
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()

    bpy.utils.unregister_class(operators.OS_PT_stacker)
    bpy.utils.unregister_class(operators.OS_OT_stacker)

    del bpy.types.WindowManager.os_stacker_settings

    bpy.utils.unregister_class(operators.OS_PG_stacker_settings)
