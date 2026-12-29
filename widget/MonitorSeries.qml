import QtQuick
import QtQuick.Shapes

Shape {
    // One filled line on a chart.
    id: series
    property int samples: 240
    property var values: []
    property color color
    anchors.fill: parent
    preferredRendererType: Shape.CurveRenderer
    readonly property var points: values.map((v, i) => Qt.point(
        width - (values.length - 1 - i) * plot_step,
        height - 2 - Math.min(1, v / plot_top) * (height - 4)))
    readonly property real plot_step: width / (series.samples - 2)
    property real plot_top: 100
    ShapePath {
        strokeColor: "transparent"
        fillGradient: LinearGradient {
            y1: 0; y2: series.height
            GradientStop { position: 0; color: Qt.rgba(series.color.r, series.color.g, series.color.b, 0.35) }
            GradientStop { position: 1; color: Qt.rgba(series.color.r, series.color.g, series.color.b, 0) }
        }
        PathPolyline {
            path: series.points.length < 2 ? [] : [...series.points,
                Qt.point(series.width, series.height), Qt.point(series.points[0].x, series.height)]
        }
    }
    ShapePath {
        strokeColor: series.color; strokeWidth: 2.2; fillColor: "transparent"; joinStyle: ShapePath.RoundJoin
        PathPolyline { path: series.points.length < 2 ? [] : series.points }
    }
}
