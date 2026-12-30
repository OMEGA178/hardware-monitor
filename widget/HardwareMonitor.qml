import qs.services
import qs.modules.common
import qs.modules.common.widgets
import qs.modules.common.functions
import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import Quickshell
import Quickshell.Io
import "Lang.js" as Lang

// Full hardware monitor. Background, blur, glass and shadow come from WidgetCard.
WidgetCard {
    id: root
    implicitWidth: 1080
    implicitHeight: column.implicitHeight + 36

    readonly property var t: Lang.t
    readonly property color fg: Appearance.colors.colOnPrimaryContainer
    readonly property color sub: ColorUtils.transparentize(fg, 0.38)
    readonly property color panel: ColorUtils.transparentize(Appearance.colors.colLayer0Base, 0.45 + Appearance.backgroundTransparency)
    readonly property color track: ColorUtils.transparentize(fg, 0.88)
    readonly property color c1: Appearance.colors.colPrimary
    readonly property color c2: Appearance.colors.colTertiary
    readonly property color c3: Appearance.colors.colSecondary

    readonly property int sample: 500        // sysmon.py period, ms
    readonly property int samples: 240       // chart samples (2 minutes)
    readonly property int frame: 42          // animation step, ms (24 Hz)
    signal tick()
    property var d: null
    property var history: ({ cpu: [], gpu: [], cpuTemp: [], gpuTemp: [], down: [], up: [], read: [], write: [] })

    function f(v, digits) { return v === null || v === undefined ? "–" : v.toFixed(digits ?? 0) }
    function pct(a, b) { return b > 0 ? 100 * a / b : 0 }
    function uptime(s) { return `${Math.floor(s / 86400)} ${t.days} ${Math.floor(s % 86400 / 3600)} ${t.hours} ${Math.floor(s % 3600 / 60)} ${t.minutes}` }
    function fanName(label, number) {
        if (label === "Pump speed") return t.pump
        return label === "Internal fan speed" ? t.internal : label || t.fanShort + number
    }

    Timer {
        interval: root.frame; repeat: true; running: root.visible
        onTriggered: root.tick()
    }

    Process {
        running: true
        command: ["python3", "-I", decodeURIComponent(Qt.resolvedUrl("sysmon.py").toString().replace("file://", ""))]
        stdout: SplitParser {
            onRead: line => {
                const s = JSON.parse(line)
                const values = { cpu: s.cpu.load, gpu: s.gpu?.load, cpuTemp: s.cpu.temp, gpuTemp: s.gpu?.hot,
                                 down: s.net.down, up: s.net.up, read: s.disk.read, write: s.disk.write }
                const next = {}
                for (const key in values) next[key] = [...root.history[key], values[key] ?? 0].slice(-root.samples)
                root.history = next
                root.d = s
            }
        }
    }

    // the icon shows only when the recorder is installed
    readonly property string recorderDir: Quickshell.env("HOME") + "/pomiary"
    property bool hasRecorder: false
    Process {
        running: true
        command: ["test", "-f", root.recorderDir + "/menu.sh"]
        onExited: code => root.hasRecorder = code === 0
    }

    property bool recording: false
    Process {
        id: recordingCheck
        command: ["systemctl", "--user", "is-active", "-q", "pomiary"]
        onExited: code => root.recording = code === 0
    }
    Timer { interval: 2000; repeat: true; triggeredOnStart: true; running: root.visible && root.hasRecorder; onTriggered: recordingCheck.running = true }
    function recorder(action) { Quickshell.execDetached(["sh", root.recorderDir + "/menu.sh"].concat(action ? [action] : [])) }

    component Panel: Rectangle {
        default property alias content: inner.data
        property string title
        property string icon
        property string note
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 1
        implicitHeight: inner.implicitHeight + 24
        radius: 20
        color: root.panel
        ColumnLayout {
            id: inner
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 12 }
            spacing: 5
            RowLayout {
                spacing: 6
                MaterialSymbol { text: icon; iconSize: 17; fill: 1; color: root.c1 }
                StyledText { Layout.fillWidth: true; text: title; font.pixelSize: 13; font.weight: Font.DemiBold; color: root.fg }
                StyledText { text: note; font.pixelSize: 11; color: root.sub }
            }
        }
    }

    component Gauge: Rectangle {
        id: gauge
        property string title
        property real percent: 0
        property string line1
        property string line2
        property color accent: root.c1
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: 196
        radius: 24
        color: root.panel
        MonitorGlide { clock: root; id: level; to: gauge.percent }

        Shape {
            id: ring
            width: 124; height: 124
            anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 10 }
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                strokeColor: root.track; strokeWidth: 11; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                PathAngleArc { centerX: 62; centerY: 62; radiusX: 54; radiusY: 54; startAngle: 135; sweepAngle: 270 }
            }
            ShapePath {
                strokeColor: gauge.accent; strokeWidth: 11; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                PathAngleArc { centerX: 62; centerY: 62; radiusX: 54; radiusY: 54; startAngle: 135
                    sweepAngle: 270 * Math.max(0.005, Math.min(1, level.value / 100)) }
            }
        }
        StyledText { anchors.centerIn: ring; text: Math.round(level.value) + "%"; font.pixelSize: 30; font.weight: Font.Bold; color: root.fg }
        StyledText { anchors { horizontalCenter: ring.horizontalCenter; bottom: ring.bottom; bottomMargin: 2 } text: gauge.title; font.pixelSize: 12; font.weight: Font.DemiBold; color: gauge.accent }
        Column {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 10 }
            StyledText { width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: gauge.line1; font.pixelSize: 13; color: root.fg }
            StyledText { width: parent.width; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: gauge.line2; font.pixelSize: 11; color: root.sub }
        }
    }

    component Chart: Panel {
        id: chart
        property var a: []
        property var b: []
        property real max: 100   // 0 = auto scale
        property string nameA
        property string nameB
        property string unit
        property int digits: 0
        readonly property real yMax: max > 0 ? max : Math.max(0.1, ...a, ...b)
        onAChanged: scroller.x = plot.step
        RowLayout {
            spacing: 12
            Repeater {
                model: [[chart.nameA, chart.a, root.c1], [chart.nameB, chart.b, root.c2]]
                delegate: StyledText {
                    required property var modelData
                    text: "● " + modelData[0] + "  " + root.f(modelData[1][modelData[1].length - 1], chart.digits) + " " + chart.unit
                    font.pixelSize: 11
                    color: modelData[2]
                }
            }
        }
        Item {
            id: plot
            Layout.fillWidth: true
            implicitHeight: 70
            clip: true
            readonly property real step: width / (root.samples - 2)
            Repeater {
                model: [0.02, 0.5, 0.98]
                delegate: Rectangle { required property real modelData; y: plot.height * modelData; width: plot.width; height: 1; color: root.track }
            }
            Item {
                id: scroller
                width: plot.width; height: plot.height
                Connections {
                    target: root
                    function onTick() { if (scroller.x > 0) scroller.x = Math.max(0, scroller.x - plot.step * root.frame / root.sample) }
                }
                MonitorSeries { samples: root.samples; values: chart.b; color: root.c2; plot_top: chart.yMax }
                MonitorSeries { samples: root.samples; values: chart.a; color: root.c1; plot_top: chart.yMax }
            }
        }
    }

    component Row2: RowLayout {
        property string name
        property string value
        property real bar: -1
        property color accent: root.c1
        Layout.fillWidth: true
        spacing: 8
        StyledText { Layout.fillWidth: true; Layout.preferredWidth: 1; elide: Text.ElideRight; text: name; font.pixelSize: 12; color: root.fg }
        Rectangle {
            visible: bar >= 0
            implicitWidth: 70; implicitHeight: 5; radius: 3
            color: root.track
            Rectangle { height: parent.height; radius: 3; width: parent.width * fill.value / 100; color: accent
                MonitorGlide { clock: root; id: fill; to: 100 * Math.max(0, Math.min(1, bar)) } }
        }
        StyledText { Layout.maximumWidth: 220; elide: Text.ElideRight; text: value; font.pixelSize: 12; color: root.sub }
    }

    ColumnLayout {
        id: column
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 18 }
        spacing: 10

        RowLayout {
            spacing: 10
            MaterialShapeWrappedMaterialSymbol {
                shape: MaterialShape.Shape.Cookie9Sided
                color: root.c1
                colSymbol: Appearance.colors.colOnPrimary
                text: "monitor_heart"
                iconSize: 18; fill: 1; padding: 7
                implicitWidth: 36; implicitHeight: 36
            }
            Column {
                Layout.fillWidth: true
                StyledText { text: root.t.title; font.pixelSize: 19; font.weight: Font.Bold; color: root.fg }
                StyledText { text: root.d ? root.d.info.os + "  ·  " + root.d.info.session + "  ·  " + root.t.kernel + " " + root.d.sys.kernel : root.t.loading; font.pixelSize: 11; color: root.sub }
            }
            StyledText { text: root.d ? root.t.running + " " + root.uptime(root.d.sys.uptime) : ""; font.pixelSize: 12; color: root.sub; Layout.rightMargin: 160 }
        }

        RowLayout {
            spacing: 10
            Gauge {
                title: "CPU"; percent: root.d?.cpu.load ?? 0
                line1: root.d ? root.f(root.d.cpu.temp) + " °C  ·  " + root.f(root.d.cpu.ghz, 2) + " GHz" : ""
                line2: root.d ? root.d.sys.cpuName.replace(/ \d+-Core Processor/, "") : ""
            }
            Gauge {
                title: "GPU"; percent: root.d?.gpu?.load ?? 0; accent: root.c2
                line1: root.d?.gpu ? root.f(root.d.gpu.temp) + " °C  ·  " + root.f(root.d.gpu.watt) + " W  ·  " + root.f(root.d.gpu.mhz) + " MHz" : ""
                line2: root.d?.info.gpuName ?? ""
            }
            Gauge {
                title: "RAM"; percent: root.d ? root.pct(root.d.ram.used, root.d.ram.total) : 0; accent: root.c3
                line1: root.d ? root.f(root.d.ram.used, 1) + " / " + root.f(root.d.ram.total, 1) + " GB" : ""
                line2: root.d ? "swap " + root.f(root.d.ram.swap, 1) + " GB  ·  cache " + root.f(root.d.sys.cached, 1) + " GB" : ""
            }
            Gauge {
                title: "VRAM"; percent: root.d?.gpu ? root.pct(root.d.gpu.vram, root.d.gpu.vramTotal) : 0; accent: root.c2
                line1: root.d?.gpu ? root.f(root.d.gpu.vram, 1) + " / " + root.f(root.d.gpu.vramTotal, 1) + " GB" : ""
                line2: root.d?.gpu ? root.t.memClock + " " + root.f(root.d.gpu.memMhz) + " MHz" : ""
            }
            Gauge {
                title: root.t.diskGauge; percent: root.d ? root.pct(root.d.disk.used, root.d.disk.total) : 0
                line1: root.d ? root.f(root.d.disk.used) + " / " + root.f(root.d.disk.total) + " GB" : ""
                line2: root.t.sysPartition
            }
        }

        RowLayout {
            spacing: 10
            Chart { title: root.t.load; icon: "speed"; a: root.history.cpu; b: root.history.gpu; nameA: "CPU"; nameB: "GPU"; unit: "%" }
            Chart { title: root.t.temps; icon: "device_thermostat"; a: root.history.cpuTemp; b: root.history.gpuTemp; nameA: "CPU"; nameB: "GPU hotspot"; unit: "°C" }
            Chart { title: root.t.network; icon: "lan"; a: root.history.down; b: root.history.up; nameA: root.t.download; nameB: root.t.upload; unit: "MB/s"; digits: 2; max: 0 }
            Chart { title: root.t.disks; icon: "hard_drive"; a: root.history.read; b: root.history.write; nameA: root.t.read; nameB: root.t.write; unit: "MB/s"; digits: 1; max: 0 }
        }

        RowLayout {
            spacing: 10
            Panel {
                title: root.t.threads; icon: "memory"
                note: root.d ? root.t.max + " " + root.f(root.d.cpu.ghzMax, 2) + " GHz  ·  L3 " + root.d.info.l3 + "  ·  " + root.d.sys.governor : ""
                RowLayout {
                    spacing: 4
                    Repeater {
                        model: root.d?.cpu.cores.length ?? 0
                        delegate: ColumnLayout {
                            id: thread
                            required property int index
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1   // equal columns whatever the label says
                            Layout.maximumWidth: 10000   // spread across the panel
                            spacing: 2
                            StyledText { Layout.alignment: Qt.AlignHCenter; text: Math.round(load.value) + "%"; font.pixelSize: 11; font.weight: Font.DemiBold; color: root.fg }
                            Rectangle {
                                Layout.alignment: Qt.AlignHCenter
                                implicitWidth: 24
                                implicitHeight: 64
                                radius: 6
                                color: root.track
                                Rectangle {
                                    anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                                    // square root scale keeps small loads visible (4% = 1/5 of the bar)
                                    height: Math.max(3, parent.height * Math.sqrt(Math.max(0, load.value) / 100))
                                    MonitorGlide { clock: root; id: load; to: root.d?.cpu.cores[thread.index] ?? 0 }
                                    radius: Math.min(6, height / 2)
                                    color: root.c1
                                }
                            }
                            StyledText { Layout.alignment: Qt.AlignHCenter; text: root.f(root.d?.threadGhz?.[thread.index], 1); font.pixelSize: 10; color: root.sub }
                        }
                    }
                }
            }
        }

        RowLayout {
            spacing: 10
            Panel {
                title: root.t.topCpu; icon: "speed"; note: root.d ? root.d.sys.processes + " " + root.t.processes : ""
                Repeater {
                    model: root.d?.topCpu.length ?? 0
                    delegate: Row2 { required property int index; name: root.d.topCpu[index]?.[0] ?? ""; value: root.f(root.d.topCpu[index]?.[1], 1) + " %"; bar: (root.d.topCpu[index]?.[1] ?? 0) / Math.max(1, root.d.topCpu[0]?.[1] ?? 1) }
                }
            }
            Panel {
                title: root.t.topRam; icon: "memory_alt"
                Repeater {
                    model: root.d?.topMem.length ?? 0
                    delegate: Row2 { required property int index; accent: root.c3; name: root.d.topMem[index]?.[0] ?? ""; value: root.f((root.d.topMem[index]?.[1] ?? 0) / 1024, 2) + " GB"; bar: (root.d.topMem[index]?.[1] ?? 0) / Math.max(1, root.d.topMem[0]?.[1] ?? 1) }
                }
            }
            Panel {
                title: root.t.partitions; icon: "storage"
                Repeater {
                    model: root.d?.mounts.length ?? 0
                    delegate: Row2 { required property int index; name: root.d.mounts[index]?.[0] ?? ""; value: root.f(root.d.mounts[index]?.[1]) + " / " + root.f(root.d.mounts[index]?.[2]) + " GB"; bar: (root.d.mounts[index]?.[1] ?? 0) / (root.d.mounts[index]?.[2] || 1) }
                }
            }
        }

        RowLayout {
            spacing: 10
            Panel {
                title: root.t.graphics; icon: "developer_board"
                Row2 { name: root.t.hotspot; value: root.d?.gpu ? root.f(root.d.gpu.hot) + " °C / " + root.f(root.d.gpu.memTemp) + " °C" : "–" }
                Row2 { name: root.t.powerLimit; value: root.d?.gpu ? root.f(root.d.gpu.cap) + " W" : "–" }
                Row2 { name: root.t.voltage; value: root.d?.gpu ? root.f(root.d.gpu.volt) + " mV" : "–" }
                Row2 { name: root.t.fan; value: root.d?.gpu ? root.f(root.d.gpu.fan) + " " + root.t.rpm + " (" + root.f(root.d.gpu.pwm) + "%)" : "–" }
                Row2 { name: "PCIe"; value: root.d?.gpu?.pcie ?? "–" }
                Row2 { name: root.t.igpu; value: root.f(root.d?.igpuTemp) + " °C" }
                RowLayout {
                    visible: root.hasRecorder
                    Layout.fillWidth: true
                    Layout.topMargin: 10
                    spacing: 6
                    Repeater {
                        model: [
                            { icon: root.recording ? "stop_circle" : "fiber_manual_record", label: root.recording ? root.t.recStop : root.t.recStart, action: "record" },
                            { icon: "compare_arrows", label: root.t.recCompare, action: "compare" },
                            { icon: "menu", label: root.t.recMenu, action: "" }
                        ]
                        delegate: RippleButton {
                            id: button
                            required property var modelData
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            implicitHeight: 52
                            buttonRadius: 14
                            colBackground: root.track
                            onClicked: {
                                if (modelData.action !== "record") root.recorder(modelData.action)
                                else Quickshell.execDetached(["python3", root.recorderDir + "/menu.py", root.recording ? "stop" : "start"])
                            }
                            contentItem: Column {
                                MaterialSymbol { anchors.horizontalCenter: parent.horizontalCenter; text: button.modelData.icon; iconSize: 22; fill: 1; color: root.c1 }
                                StyledText { anchors.horizontalCenter: parent.horizontalCenter; text: button.modelData.label; font.pixelSize: 11; color: root.fg }
                            }
                        }
                    }
                }
            }
            Panel {
                title: root.t.cooling; icon: "mode_fan"
                StyledText { text: root.t.fansPump; font.pixelSize: 11; color: root.sub }
                RowLayout {
                    spacing: 2
                    Repeater {
                        model: root.d?.fans.length ?? 0
                        delegate: MonitorBar {
                            clock: root
                            required property int index
                            readonly property var fan: root.d?.fans[index] ?? ["", 0, 0]
                            to: fan[2] / (fan[0] === "Pump speed" ? 3000 : 2000)
                            value: fan[2]
                            name: root.fanName(fan[0], fan[1])
                        }
                    }
                }
                StyledText { text: root.t.tempsC; font.pixelSize: 11; color: root.sub }
                RowLayout {
                    spacing: 2
                    Repeater {
                        model: root.d?.temps.length ?? 0
                        delegate: MonitorBar {
                            clock: root
                            required property int index
                            readonly property var sensor: root.d?.temps[index] ?? ["board", 0, 0]
                            accent: root.c2
                            to: (sensor[2] ?? 0) / 100
                            value: root.f(sensor[2]) + "°"
                            name: root.t[sensor[0]] + (sensor[1] ? " " + sensor[1] : "")
                        }
                    }
                }
            }
            Panel {
                title: root.t.computer; icon: "computer"
                Row2 { name: root.t.motherboard; value: root.d?.sys.board ?? "" }
                Row2 { name: "BIOS"; value: root.d?.info.bios ?? "" }
                Row2 { name: root.t.loadavg; value: root.d ? root.d.sys.loadavg.map(v => v.toFixed(2)).join("  ") : "" }
                Row2 { name: root.t.packages; value: root.d ? root.d.info.rpm + " rpm  ·  " + root.d.info.flatpak + " flatpak" : "" }
                Row2 { name: root.t.network; value: root.d?.netInfo ? root.d.netInfo.iface + (root.d.netInfo.link ? "  ·  " + root.d.netInfo.link + " Mb/s" : "") : root.t.netNone }
                Row2 { name: root.t.ip; value: root.d?.netInfo?.ip ?? "–" }
                Row2 { name: root.t.sinceBoot; value: root.d?.netInfo ? root.f(root.d.netInfo.rxTotal, 2) + " / " + root.f(root.d.netInfo.txTotal, 2) + " GB" : "–" }
                Repeater {
                    model: root.d?.info.drives.length ?? 0
                    delegate: Row2 { required property int index; name: root.d.info.drives[index][0]; value: root.f(root.d.info.drives[index][1]) + " GB" }
                }
                Repeater {
                    model: root.d?.batteries.length ?? 0
                    delegate: Row2 { required property int index; name: root.d.batteries[index]?.[0] ?? ""; value: (root.d.batteries[index]?.[1] ?? 0) + "%" }
                }
            }
        }
    }
}
