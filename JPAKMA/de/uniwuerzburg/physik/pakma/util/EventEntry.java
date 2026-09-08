package de.uniwuerzburg.physik.pakma.util;

import java.util.*;
import java.text.*;


/**
 * EventLog
 *
 * @version $Revision: 1.4 $
 */

public class EventEntry {
    protected static DateFormat dateFormat 
        = DateFormat.getDateTimeInstance( DateFormat.MEDIUM, 
                                          DateFormat.SHORT );
    private Date date;
    private int priority;
    private String source;
    private String message;

    public EventEntry( int priority, String source, String message ) {
        date = new Date();
        this.priority = priority;
        this.source = source;
        this.message = message;
    }
        
    public String getTimestamp() {
        return dateFormat.format( date );
    }

    public String getSource() {
        return source;
    }

    public String getMessage() {
        return message;
    }

    public int getPriority() {
        return priority;
    }

    public String toString() {
        return getTimestamp()+": "+getMessage();
    }
}

