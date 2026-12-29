import qs.modules.common.widgets
import QtQuick
import QtQuick.Layouts

// Vertical bar with the value above and the name below.
ColumnLayout {
    id: bar
    required property var clock   // the monitor: animation tick and colours
    property real to: 0           // fill, 0..1
    property string value
    property string name
    property color accent: clock.c1
    Layout.fillWidth: true
    Layout.preferredWidth: 1
    Layout.maximumWidth: 10000
    spacing: 2
    StyledText { Layout.alignment: Qt.AlignHCenter; text: bar.value; font.pixelSize: 11; font.weight: Font.DemiBold; color: bar.clock.fg }
    Rectangle {
        Layout.alignment: Qt.AlignHCenter
        implicitWidth: 18; implicitHeight: 56; radius: 6
        color: bar.clock.track
        Rectangle {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
            height: Math.max(3, parent.height * level.value)
            radius: Math.min(6, height / 2)
            color: bar.accent
            MonitorGlide { clock: bar.clock; id: level; to: Math.max(0, Math.min(1, bar.to)) }
        }
    }
    StyledText { Layout.alignment: Qt.AlignHCenter; text: bar.name; font.pixelSize: 10; color: bar.clock.sub }
}
