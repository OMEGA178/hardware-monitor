import QtQuick

// Size follows the screen: 100% at 1440 px height (MonitorPanel is 1080 px wide).
Item {
    id: root
    required property var widget
    readonly property real fit: Math.min((widget.scaledScreenHeight || 1440) / 1440, (widget.scaledScreenWidth || 2560) / 2560)
    implicitWidth: panel.implicitWidth * fit
    implicitHeight: panel.implicitHeight * fit

    MonitorPanel {
        id: panel
        widget: root.widget
        width: implicitWidth
        height: implicitHeight
        scale: root.fit
        transformOrigin: Item.TopLeft
        // render to a texture first, otherwise scaled text gets ragged
        layer.enabled: root.fit !== 1
        layer.smooth: true
        layer.mipmap: true
        layer.textureSize: Qt.size(Math.round(width * Math.max(1, root.fit)), Math.round(height * Math.max(1, root.fit)))
    }
}
