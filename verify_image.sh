#!/bin/bash
# Script para verificar la imagen del diagrama de arquitectura

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  🔍 VERIFICACIÓN DE IMAGEN DE ARQUITECTURA                  ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

IMAGE_PATH="images/architecture-diagram.png"

if [ -f "$IMAGE_PATH" ]; then
    echo "✅ Imagen encontrada: $IMAGE_PATH"
    echo ""
    
    # Obtener información de la imagen
    if command -v file &> /dev/null; then
        echo "📊 Información de la imagen:"
        file "$IMAGE_PATH"
        echo ""
    fi
    
    # Obtener tamaño
    SIZE=$(du -h "$IMAGE_PATH" | cut -f1)
    echo "📏 Tamaño del archivo: $SIZE"
    echo ""
    
    # Verificar dimensiones (si sips está disponible en macOS)
    if command -v sips &> /dev/null; then
        echo "📐 Dimensiones:"
        sips -g pixelWidth -g pixelHeight "$IMAGE_PATH" | grep -E "pixelWidth|pixelHeight"
        echo ""
    fi
    
    echo "✅ Todo listo para visualizar!"
    echo ""
    echo "🚀 Para ver la imagen en el proyecto:"
    echo "   1. Inicia el servidor: python server.py"
    echo "   2. Abre: http://localhost:8000"
    echo "   3. Navega a la sección 'Architecture'"
    echo ""
    
else
    echo "❌ Imagen NO encontrada: $IMAGE_PATH"
    echo ""
    echo "📝 Instrucciones para agregar la imagen:"
    echo ""
    echo "1. Guarda la imagen que enviaste como:"
    echo "   images/architecture-diagram.png"
    echo ""
    echo "2. Ruta completa:"
    echo "   $PWD/$IMAGE_PATH"
    echo ""
    echo "3. Formatos aceptados: PNG, JPG"
    echo "   Tamaño recomendado: 900-1200px de ancho"
    echo ""
    echo "4. Después de guardar, ejecuta nuevamente:"
    echo "   ./verify_image.sh"
    echo ""
fi

echo "═══════════════════════════════════════════════════════════════"
