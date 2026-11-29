# -*- coding: utf-8 -*-
"""
Captura de pantalla de la ventana de la aplicación (solo se usa en el modo --evidencia).

En macOS se le pide a la propia ventana que se dibuje sobre una imagen (AppKit), así no
hace falta el permiso de "Grabación de pantalla". En otros sistemas se usa Pillow
(ImageGrab) recortando el área que ocupa la ventana.
"""
import sys


def capturar_ventana(root, ruta_png):
    """Guarda en `ruta_png` una imagen de la ventana `root`. Devuelve True si lo logró."""
    root.update_idletasks()
    root.update()
    if sys.platform == "darwin":
        try:
            import AppKit  # pyobjc-framework-Cocoa
            for ventana in AppKit.NSApp.windows():
                if ventana.isVisible() and ventana.title() == root.title():
                    # superview del contentView = ventana completa (incluye la barra de título)
                    vista = ventana.contentView().superview() or ventana.contentView()
                    rect = vista.bounds()
                    rep = vista.bitmapImageRepForCachingDisplayInRect_(rect)
                    vista.cacheDisplayInRect_toBitmapImageRep_(rect, rep)
                    datos = rep.representationUsingType_properties_(
                        AppKit.NSBitmapImageFileTypePNG, None)
                    return bool(datos.writeToFile_atomically_(ruta_png, True))
        except ImportError:
            pass
    try:
        from PIL import ImageGrab
        x, y = root.winfo_rootx(), root.winfo_rooty()
        w, h = root.winfo_width(), root.winfo_height()
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(ruta_png)
        return True
    except Exception as error:  # noqa: BLE001 - la captura es opcional
        print(f"No se pudo capturar la ventana: {error}")
        return False
