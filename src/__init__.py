import bpy

classes = []

#for _class in operators.classes:
# classes.append(_class)


def register():   
    for _class in classes:
        bpy.utils.register_class(_class)


def unregister():
    for _class in reversed(classes):
        bpy.utils.unregister_class(_class)
