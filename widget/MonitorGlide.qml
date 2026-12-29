import QtQuick

// A number easing towards `to`; nothing is repainted while it rests.
Item {
    id: glide
    required property var clock   // provides the `tick` signal and its length `frame`
    property real to: 0
    property real value: 0
    visible: false
    Connections {
        target: glide.clock
        function onTick() {
            if (glide.value !== glide.to)
                glide.value = Math.abs(glide.to - glide.value) < 0.05 ? glide.to
                    : glide.value + (glide.to - glide.value) * Math.min(1, glide.clock.frame / 120)
        }
    }
}
