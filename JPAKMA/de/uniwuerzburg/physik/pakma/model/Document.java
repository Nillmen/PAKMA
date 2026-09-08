package de.uniwuerzburg.physik.pakma.model;

import java.util.*;
import java.io.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.util.xml.*;

/**
 * Document
 *
 * @version $Revision: 1.45 $
 * @see Model
 **/

public class Document extends Observable {
    private final static boolean DEBUG = false;
    public final static String NOTIFY_DOCUMENT_WILL_LOAD = "document:willload";
    public final static String NOTIFY_DOCUMENT_LOADED = "document:loaded";
    public final static String NOTIFY_DOCUMENT_CLEAR = "document:clear";
    public final static String NOTIFY_DOCUMENT_MODEL_ADD = "document:add";
    public final static String NOTIFY_DOCUMENT_MODEL_REMOVE = "document:remove";
    public final static String defaultModelPrefix = "Obj";

    private Hashtable widgetData;
    private Vector accessListeners = null;
    private String title;
    private String creator;
    private String author;
    private Date creationDate;
    private Date modificationDate;
    private String keywords;
    private boolean modified = false;
    private URL context = null;

    public Document() {
        this( null );
    }

    public Document( URL context ) {
        setContext( context );
        widgetData = new Hashtable();
    }

    public void setContext( URL context ) {
        this.context = context;
    }

    public URL getContext() {
        return context;
    }

    // ----------------------------------------------------------------

    public void addAccessListener( DocumentAccessEventListener l ) {
        if ( accessListeners==null )
            accessListeners = new Vector();
        if ( !accessListeners.contains( l ) )
            accessListeners.add( l );
    }

    public void removeAccessListener( DocumentAccessEventListener l ) {
        if ( accessListeners!=null ) {
            accessListeners.remove( l );
            if ( accessListeners.isEmpty() )
                accessListeners = null;
        }
    }

    protected void fireAccessEvent( DocumentAccessEvent e ) {
        if ( accessListeners!=null ) {
            Iterator i = accessListeners.iterator();
            while ( i.hasNext() ) {
                DocumentAccessEventListener l
                    = (DocumentAccessEventListener)i.next();
                l.documentAccessEvent( e );
            }
        }
    }

    protected boolean hasAccessListeners() {
        return accessListeners!=null;
    }

    // ----------------------------------------------------------------

    private NotificationQueue eventQueue = new NotificationQueue();
    private int queueLevel = 0;
    private int asyncNotifactionLevel = 0;

    public boolean isTransaction() {
        return queueLevel>0;
    }

    public synchronized int beginTransaction() {
        return ++queueLevel;
    }

    public synchronized void endTransaction() {
        if ( queueLevel>0 ) {
            if ( --queueLevel==0 ) {
                eventQueue.fireEvents();
            }
        }
        if ( queueLevel>0 && asyncNotifactionLevel>0 )
           if ( eventQueue.getTimeSinceLastRollOut()>60 )
               eventQueue.fireEventsAsync();
    }

    protected int getTransactionLevel() {
        return queueLevel;
    }

    public void fireModelChangeEvent( Model model ) {
        if ( queueLevel>0 )
            eventQueue.addEvent( new NotificationEvent( model ) );
        else
            model.notifyObservers();
    }

    public void fireChangeEvent( Model model ) {
        setChanged();
        if ( queueLevel>0 )
            eventQueue.addEvent( new NotificationEvent( this, model ) );
        else
            notifyObservers( model );
    }

    public synchronized void enterAsyncNotifications() {
        if ( asyncNotifactionLevel++==0 )
            beginTransaction();
    }

    public synchronized void leaveAsyncNotifications() {
        if ( asyncNotifactionLevel>0 ) {
            if ( --asyncNotifactionLevel==0 ) {
                endTransaction();
            }
        }
    }

    public boolean isAsyncNotifications() {
        return asyncNotifactionLevel>0;
    }

    public void pauseAsyncTransactions() {
    }

    public void resumeAsyncTransactions() {
    }

    // ----------------------------------------------------------------

    public boolean isModified() {
        return modified;
    }

    public void clearModified() {
        modified = false;
    }

    public void setModified() {
        modified = true;
    }

    public void setModified( boolean modified ) {
        this.modified = modified;
    }
    
    public Iterator getIterator() {
        return new EnumIterator( widgetData.keys() );
    }

    public String getTitle() {
        return title;
    }

    public void setTitle( String title ) {
        this.title = title;
    }

    public String getAuthor() {
        return author;
    }

    public void setAuthor( String author ) {
        this.author = author;
    }

    public Model get( String name ) {
        Model m = (Model)widgetData.get( name );
        if ( hasAccessListeners() )
            fireAccessEvent( new DocumentAccessEvent( this,
                                                      AccessEvent.GET_EVENT,
                                                      m ) );
        return m;
    }

    public Model get( Object name ) {
        return get( name.toString() );
    }

    public Set getKeys() {
        return widgetData.keySet();
    }

    /**
     * Konstruiert einen eindeutigen Namen fuer ein Widget
     **/
    public synchronized String getDefaultName( String prefix ) {
        if ( prefix==null )
            prefix = defaultModelPrefix;
        else {
            int i = prefix.lastIndexOf( '.' )+1;
            if ( i>0 )
                prefix = prefix.substring( i );
            if ( prefix.length()==0 )
                prefix = defaultModelPrefix;
        }
        for ( int i=1; i<getCount()+2; i++ ) {
            String name = prefix + i;
            if ( !widgetData.containsKey( name ) )
                return name;
        }
        return null;
    }

    public boolean put( Model widgetModel ) {
        if ( widgetModel==null )
            return false;

        String name = widgetModel.getName();

        if ( name==null )
            return false;

        Model prevModel = (Model)widgetData.get( name );

        synchronized( widgetData ) {
            if ( DEBUG && prevModel!=null )
                EventLog.out.put( EventLog.INFO, this,
                                  "Object '"+name+"' replaced!" );
            widgetData.put( name, widgetModel );
        }

        if ( hasAccessListeners() )
            fireAccessEvent( new DocumentAccessEvent( this,
                                                  prevModel==null
                                                  ?AccessEvent.CREATE_EVENT
                                                  :AccessEvent.PUT_EVENT,
                                                  widgetModel ) );
        setModified();
        fireChangeEvent( widgetModel );
        NotificationCenter.sharedCenter().publish( this, NOTIFY_DOCUMENT_MODEL_ADD, widgetModel );
        return true;
    }

    public Model remove( String name ) {
        if ( name==null )
            return null;
        else {
            Model wm = (Model)widgetData.remove( name );
            if ( hasAccessListeners() )
                fireAccessEvent( new DocumentAccessEvent( this,
                                                AccessEvent.REMOVE_EVENT,
                                                wm ) );
            if ( wm!=null ) {
                setModified();
                fireChangeEvent( wm );
                NotificationCenter.sharedCenter().publish( this, NOTIFY_DOCUMENT_MODEL_REMOVE, wm );
            }
            return wm;
        }
    }

    public Model remove( Model widgetModel ) {
        return remove( widgetModel.getName() );
    }

    private void clearDocument() {
        widgetData.clear();
        setModified();
    }

    public void clear() {
        clearDocument();
        fireChangeEvent( null );
        NotificationCenter.sharedCenter().publish( this, NOTIFY_DOCUMENT_CLEAR, null );
    }
    
    public boolean contains( String name ) {
        return widgetData.containsKey( name );
    }

    public boolean contains( Model widgetModel ) {
        if ( widgetModel==null )
            return false;
        try {
            return contains( widgetModel.getName() );
        } catch ( Exception e ) {
            e.printStackTrace();
        }
        return false;
    }

    public int getCount() {
        return widgetData.size();
    }

    public boolean isEmpty() {
        return getCount()==0;
    }

    public boolean read( Reader rd ) {
        NotificationCenter.sharedCenter().publish( this, NOTIFY_DOCUMENT_WILL_LOAD, null );
        DocumentReader xr = new DocumentReader( this );
        XMLReader xs = new XMLReader( rd, xr );

        clearDocument();
        beginTransaction();
        try {
            fireChangeEvent( null ); // muss der erste Event ist
            xs.scan();
        } finally {
            clearModified();
            endTransaction();
        }
        NotificationCenter.sharedCenter().publish( this, NOTIFY_DOCUMENT_LOADED, null );
        return xr.isDocumentOk();
    }

    public boolean read( InputStream is, String encoding ) {
        InputStreamReader isr = null;
        try {
            isr = new InputStreamReader( is, encoding );
        } catch ( Exception e ) {
            isr = new InputStreamReader( is );
        }
        return read( new BufferedReader( isr ) );
    }

    public void write( Writer wr ) {
        PrintWriter p;

        if ( wr instanceof PrintWriter )
            p = (PrintWriter)wr;
        else
            p = new PrintWriter( wr );

        XMLWriter xs = new XMLWriter( p );
        DocumentWriter xw = new DocumentWriter( this, xs );
        xw.write();
    }

    public void write( OutputStream os, String encoding ) {
        OutputStreamWriter osw = null;
        try {
            osw = new OutputStreamWriter( os, encoding );
        } catch ( Exception e ) {
            osw = new OutputStreamWriter( os );
        }
        write( new BufferedWriter( osw ) );
    }
}

class NotificationEvent {
    private Observable source;
    private Object arg;

    public NotificationEvent( Observable source ) {
        this( source, null );
    }

    public NotificationEvent( Observable source, Object arg ) {
        this.source = source;
        this.arg = arg;
    }

    public Observable getSource() {
        return source;
    }

    public Object getArg() {
        return arg;
    }
}

/*
 * Die NotificationQueue sammelt alle notwendigen update()-Events
 * chronologisch und verhindert mehrfache update()-Events fuer das
 * gleiche Zielobjekt. Da eine Hashtable effektiv im Nachschlagen der
 * bereits vorhandenen Events ist, aber keine Informationen ueber die
 * Reihenfolge der eingegangenen Ereignisse enhaelt, werden die Events
 * zusaetzlich in einem Vektor abgelegt.
 *
 * NotificationQueue ist thread safe (hoffe ich)
 */
class NotificationQueue {
    final static boolean DEBUG = false;
    final static boolean DEBUG_VERBOSE = false;
    final static int INITIAL_QUEUE_SIZE = 64;
    private Hashtable sources;
    private Vector events;
    private FireEventsThread eventThread = null;
    private long tLast = 0;

    public NotificationQueue() {
        sources = new Hashtable( INITIAL_QUEUE_SIZE );
        events = new Vector( INITIAL_QUEUE_SIZE );
        eventThread = new FireEventsThread();
        eventThread.start();
    }

    public synchronized void addEvent( NotificationEvent event ) {
        if ( sources.put( event.getSource(), event )==null )
            events.add( event );
    }

    public synchronized void clearEvents() {
        clearQueue();
    }

    protected void clearQueue() {
        sources.clear();
        events.clear();
    }

    public synchronized boolean hasEvents() {
        return events.size()>0;
    }

    public synchronized int size() {
        return events.size();
    }

    public void fireEvents() {
        Object e[];
        synchronized( this ) {
            if ( !hasEvents() )
                return;
            e = events.toArray();
            clearQueue();
        }
        long t = System.currentTimeMillis();
        if ( DEBUG ) {
            long dt = t-tLast;
            System.out.println( "NotificationQueue.fireEvents(): dt="+dt
                                +", delivering "+e.length+" events" );
        }
        tLast = t;
        for ( int i=0; i<e.length; i++ ) {
            NotificationEvent event = (NotificationEvent)e[i];
            try {
                event.getSource().notifyObservers( event.getArg() );
            } catch ( Exception ex ) {
                Object arg = event.getArg();
                if ( arg!=null && arg instanceof Model )
                    EventLog.out.put( EventLog.ERROR, this,
                                      "Dispatching event to "
                                      +((Model)arg).getName()
                                      +" severely failed" );
                else
                    EventLog.out.put( EventLog.ERROR, this,
                                      "Event dispatching severely failed! "
                                      +"Sender: '"
                                      +event.getSource().getClass().getName()
                                      +"' Payload: '"
                                      +arg+"'" );
            }
        }
    }

    public synchronized void fireEventsAsync() {
        if ( eventThread.isBusy() ) {
            if ( DEBUG_VERBOSE )
                System.out.println( "NotificationQueue.fireEventsAsync(): deferred, "
                                    +events.size()+" events pending" );
            return;
        }

        if ( !hasEvents() )
            return;

        long t = System.currentTimeMillis();
        Object e[] = events.toArray();
        if ( DEBUG ) {
            long dt = t-tLast;
            System.out.println( "NotificationQueue.fireEventsAsync(): dt="+dt
                                +", delivering "+e.length+" events" );
        }
  
        if ( eventThread.deliver( e ) ) {
            clearQueue();
            tLast = t;
        }
  }

    public long getTimeSinceLastRollOut() {
        return System.currentTimeMillis()-tLast;
    }

    private class FireEventsThread extends Thread {
        private final int timeout = 500;
        private boolean running = true;
        private boolean busy = false;
        private Object events[] = null;

        public final boolean isBusy() {
            return busy;
        }

        public boolean deliver( Object[] e ) {
            if ( !busy ) {
                synchronized( this ) {
                    if ( busy )
                        return false;
                    this.events = e;
                    notifyAll();
                }
                return true;
            }
            return false;
        }
        
        protected synchronized Object[] waitForEvents() {
            try {
                busy = false;
                wait( timeout );
            } catch ( InterruptedException e ) {
            } finally {
                busy = true;
            }
            Object[] e = events;
            events = null;
            return e;
        }

        public void run() {
            long t0 = 0, t1 = 0;

            while ( running ) {
                Object[] e = waitForEvents();

                if ( e==null ) {
                    if ( DEBUG_VERBOSE )
                        System.out.println( "FireEventsThread.run(): no pending events" );
                    continue;
                }

                try {
                    if ( DEBUG ) {
                        System.out.println( "FireEventsThread.run(): dispatching "+e.length+" events" );
                        t0 = System.currentTimeMillis();
                    }
                    for ( int i=0; i<e.length; i++ ) {
                        NotificationEvent event = (NotificationEvent)e[i];
                        try {
                            event.getSource().notifyObservers( event.getArg() );
                        } catch ( Exception ex ) {
                            Object arg = event.getArg();
                            if ( arg!=null && arg instanceof Model )
                                EventLog.out.put( EventLog.ERROR, this,
                                                  "Dispatching event to "
                                                  +((Model)arg).getName()
                                                  +" severely failed" );
                            else
                                EventLog.out.put( EventLog.ERROR, this,
                                                  "Event dispatching severely failed! "
                                                  +"Sender: '"
                                                  +event.getSource().getClass().getName()
                                                  +"' Payload: '"
                                                  +arg+"'" );
                        }
                    }
                } finally {
                    if ( DEBUG ) {
                        t1 = System.currentTimeMillis();
                        System.out.println( "FireEventsThread.run(): roll out took "+(t1-t0)+" ms" );
                    }
                }
            }
        }
    }
}
