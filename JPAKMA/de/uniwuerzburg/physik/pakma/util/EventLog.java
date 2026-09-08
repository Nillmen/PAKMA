package de.uniwuerzburg.physik.pakma.util;

import java.util.*;
import java.io.*;
import de.uniwuerzburg.physik.pakma.util.xml.*;

/**
 * EventLog
 *
 * @version $Revision: 1.10 $
 */

public class EventLog extends Observable {
    public static final int DEBUG     = 0;
    public static final int INFO      = 1;
    public static final int MSG       = 2;
    public static final int WARN      = 6;
    public static final int ERROR     = 7;
    public static final int EXCEPTION = 8;
    public static final int PANIC     = 9;

    private Vector events;
    private int priorityThreshold;
    public static EventLog out = new EventLog();

    protected EventLog() {
        events = new Vector();
        priorityThreshold = 0;
    }

    public static EventLog getInstance() {
        if ( out==null )
            out = new EventLog();
        return out;
    }

    public Iterator iterator() {
        return events.iterator();
    }

    public int getSize() {
        return events.size();
    }

    public EventEntry getEntry( int idx ) {
        try {
            return (EventEntry)events.elementAt( idx );
        } catch ( Exception e ) {
            return null;
        }
    }

    public void put( int priority, String creator, String message ) {
        if ( priority>=priorityThreshold ) {
            EventEntry entry = new EventEntry( priority, creator, message );
            events.add( entry );
            setChanged();
            notifyObservers( entry );
            if ( priority>=ERROR || priority<0 )
                System.err.println( entry.toString() );
        }
    }

    public void put( int priority, Object creator, String message ) {
        put( priority,
             creator==null?"<undefined>":creator.getClass().getName(),
             message );
    }

    public void put( int priority, Object creator, Throwable event ) {
        put( priority, creator, event.getMessage() );
    }

    public void write( PrintWriter wr ) {
        XMLWriter xw = new XMLWriter( wr );
        Iterator i = events.iterator();

        xw.xmlBegin( "eventlog", "eventlog.dtd" );
        while ( i.hasNext() ) {
            EventEntry entry = (EventEntry)i.next();
            xw.xmlElementOpen( "event" );
            xw.xmlAttribute( "priority",
                             String.valueOf( entry.getPriority() ) );
            xw.xmlElement( "timestamp", entry.getTimestamp() );
            xw.xmlElement( "source", entry.getSource() );
            xw.xmlElement( "message", entry.getMessage() );
            xw.xmlElementClose();
        }
        xw.xmlEnd();
        xw.flush();
    }

    public void write( Writer wr ) {
        write( new PrintWriter( wr ) );
    }

    public void setPriorityThreshold( int threshold ) {
        if ( threshold<0 )
            threshold = -1;
        priorityThreshold = threshold;
    }

    public int getPriorityThreshold() {
        return priorityThreshold;
    }

    protected void clear() {
        events.clear();
        setChanged();
        notifyObservers( null );
    }
}
