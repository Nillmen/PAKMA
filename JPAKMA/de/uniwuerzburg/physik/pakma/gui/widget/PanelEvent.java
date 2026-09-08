package de.uniwuerzburg.physik.pakma.gui.widget;

import java.util.EventObject;

public class PanelEvent extends EventObject {
    public final static int ADD_WIDGET_EVENT = 0;
    public final static int REMOVE_WIDGET_EVENT = 1;

    private Object object;
    private int id;

    public PanelEvent( Object source, int id, Object object ) {
        super( source );
        this.id = id;
        this.object = object;
    }

    public int getID() {
        return id;
    }

    public Object getObject() {
        return object;
    }
}
