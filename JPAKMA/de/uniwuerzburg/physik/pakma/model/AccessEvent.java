package de.uniwuerzburg.physik.pakma.model;

import java.util.EventObject;

public abstract class AccessEvent extends EventObject {
    public final static int GET_EVENT = 0;
    public final static int PUT_EVENT = 1;
    public final static int REMOVE_EVENT = 2;
    public final static int CREATE_EVENT = 3;

    private int id;
    private Object data;

    public AccessEvent( Object source, int id, Object data ) {
        super( source );
        this.id = id;
        this.data = data;
    }

    public int getID() {
        return id;
    }

    public Object getData() {
        return data;
    }
}
