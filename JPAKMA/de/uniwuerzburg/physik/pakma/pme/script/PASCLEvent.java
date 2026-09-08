package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.EventObject;

public class PASCLEvent extends EventObject {
    private final static Object NULL_SOURCE = new Object();
    public final static int COMPILE_START_EVENT = 1;
    public final static int COMPILE_STOP_EVENT = 2;
    public final static int COMPILE_ERROR_EVENT = 3;
    public final static int COMPILE_WARNING_EVENT = 4;
    public final static int RUNTIME_ERROR_EVENT = 5;
    public final static int RUNTIME_WARNING_EVENT = 6;
    public final static int RUNTIME_START_EVENT = 7;
    public final static int RUNTIME_STOP_EVENT = 8;
    public final static int RUNTIME_PAUSE_EVENT = 9;
    public final static int RUNTIME_RESUME_EVENT = 10;
    public final static int RUNTIME_PRINT_EVENT = 11;
    public final static int RUNTIME_PRINTLN_EVENT = 12;

    private int id;
    private long pos;
    private long row;
    private long col;
    private String msg;

    public PASCLEvent( Object source, int id, 
                       long pos, long col, long row, String msg ) {
        super( source==null?NULL_SOURCE:source );
        this.id = id;
        this.pos = pos;
        this.row = row;
        this.col = col;
        this.msg = msg;
    }

    public PASCLEvent( Object source, int id, String msg ) {
        this( source, id, -1, -1, -1, msg );
    }

    public long getPos() {
        return pos;
    }

    public long getRow() {
        return row;
    }

    public long getColumn() {
        return col;
    }

    public int getID() {
        return id;
    }

    public String getMessage() {
        return msg;
    }
}
