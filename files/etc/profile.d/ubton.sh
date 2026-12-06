# Ubton OS session defaults.
# Keep the browser and GTK apps from reserving memory they do not need.

export MALLOC_ARENA_MAX=2
export GTK_OVERLAY_SCROLLING=0
export XDG_CURRENT_DESKTOP=Ubton
export XDG_SESSION_DESKTOP=ubton
export DESKTOP_SESSION=ubton

# Do not let applications spawn a second compositor or a GNOME session bus.
unset CLUTTER_BACKEND
