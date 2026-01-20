"""Tkinter overlay for interactive region selection."""

import tkinter as tk

from .config import Region


class RegionSelector:
    """Fullscreen overlay for click-drag region selection."""

    def __init__(self) -> None:
        self.start_x: int = 0
        self.start_y: int = 0
        self.current_x: int = 0
        self.current_y: int = 0
        self.region: Region | None = None
        self._cancelled: bool = False

    def select(self) -> Region | None:
        """
        Launch the region selection overlay.

        Returns the selected Region or None if cancelled (ESC pressed).
        """
        root = tk.Tk()
        root.title("Select Region")

        # Make fullscreen with semi-transparent overlay
        root.attributes("-fullscreen", True)
        root.configure(bg="gray")

        # Create canvas for drawing selection rectangle
        canvas = tk.Canvas(root, highlightthickness=0, bg="gray")
        canvas.pack(fill=tk.BOTH, expand=True)

        def set_transparency() -> None:
            """Set transparency after window is mapped."""
            try:
                root.attributes("-alpha", 0.25)
            except tk.TclError:
                pass  # Transparency not supported

        # Set transparency after window is visible
        root.after(50, set_transparency)

        # Selection rectangle and border rectangles
        rect_id: int | None = None
        border_ids: list[int] = []

        # Instructions label
        label = tk.Label(
            root,
            text="Click and drag to select region. Press ESC to cancel.",
            font=("Helvetica", 18, "bold"),
            bg="gray",
            fg="white",
        )
        label.place(relx=0.5, rely=0.05, anchor=tk.CENTER)

        def on_press(event: tk.Event) -> None:
            nonlocal rect_id, border_ids
            self.start_x = event.x_root
            self.start_y = event.y_root
            self.current_x = event.x_root
            self.current_y = event.y_root

            # Clear existing rectangles
            if rect_id is not None:
                canvas.delete(rect_id)
            for bid in border_ids:
                canvas.delete(bid)
            border_ids = []

            # Create layered borders for maximum visibility
            # Outer black border (creates contrast)
            border_ids.append(canvas.create_rectangle(
                event.x, event.y, event.x, event.y,
                outline="black", width=5
            ))
            # Bright yellow middle border
            rect_id = canvas.create_rectangle(
                event.x, event.y, event.x, event.y,
                outline="#FFFF00", width=3
            )
            # Inner black border
            border_ids.append(canvas.create_rectangle(
                event.x, event.y, event.x, event.y,
                outline="black", width=1
            ))

        def on_drag(event: tk.Event) -> None:
            nonlocal rect_id, border_ids
            self.current_x = event.x_root
            self.current_y = event.y_root

            # Update rectangles
            x1 = self.start_x
            y1 = self.start_y
            x2 = self.current_x
            y2 = self.current_y

            if rect_id is not None:
                canvas.coords(rect_id, x1, y1, x2, y2)
            # Update outer border
            if len(border_ids) > 0:
                canvas.coords(border_ids[0], x1 - 2, y1 - 2, x2 + 2, y2 + 2)
            # Update inner border
            if len(border_ids) > 1:
                canvas.coords(border_ids[1], x1 + 2, y1 + 2, x2 - 2, y2 - 2)

        def on_release(event: tk.Event) -> None:
            self.current_x = event.x_root
            self.current_y = event.y_root

            # Calculate region
            left = min(self.start_x, self.current_x)
            top = min(self.start_y, self.current_y)
            right = max(self.start_x, self.current_x)
            bottom = max(self.start_y, self.current_y)

            width = right - left
            height = bottom - top

            if width > 0 and height > 0:
                self.region = Region(left=left, top=top, width=width, height=height)

            root.quit()

        def on_escape(event: tk.Event) -> None:
            self._cancelled = True
            root.quit()

        # Bind events
        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        root.bind("<Escape>", on_escape)

        # Run the main loop
        root.mainloop()
        root.destroy()

        if self._cancelled:
            return None
        return self.region


def select_region() -> Region | None:
    """
    Convenience function to launch region selection.

    Returns the selected Region or None if cancelled.
    """
    selector = RegionSelector()
    return selector.select()
