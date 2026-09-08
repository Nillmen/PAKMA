package de.uniwuerzburg.physik.pakma.pme.script;

import de.uniwuerzburg.physik.pakma.model.Document;
import de.uniwuerzburg.physik.pakma.model.Model;
import java.util.Hashtable;
import java.util.LinkedList;
import java.util.Iterator;
import java.util.Enumeration;
import java.util.Observer;
import java.util.Observable;

public class Script {
    private final static boolean DEBUG = false;
    public final static String PAUSE_EVENT = "pause";
    public final static String RESUME_EVENT = "resume";
    public final static String EXIT_EVENT = "exit";
    private ScriptNode script;
    private LocalVarStack stack;
    private VarTable vars;
    private ModelTable models;
    private boolean stopExecution = false;
    private boolean pauseExecution = false;
    private boolean stepMode = false;
    private boolean stepExecution = false;
    private EventTable events = new EventTable();
    private ModelEventTable modelEvents = new ModelEventTable();
    
    private ScriptNode exitEvent = ScriptNode.NULL;
    private ScriptNode pauseEvent = ScriptNode.NULL;

    public Script() {
        this( ScriptNode.NULL, null, null, null );
    }

    public Script( ScriptNode script, LocalVarStack stack, VarTable vars, ModelTable models ) {
        this.script = script;
        this.stack = stack;
        this.vars = vars;
        this.models = models;
        events.put( new EventEntry( PAUSE_EVENT ) );
        events.put( new EventEntry( RESUME_EVENT ) );
        events.put( new EventEntry( EXIT_EVENT ) );
    }

    public void setScript( ScriptNode script ) {
        this.script = script;
    }

    public void reset() {
        RealDataObj.setNumberFormat( null );
    }
    
    public void eval() {
        try {
            stack.clear();
            script.eval();
        } finally {
            stopExecution = false;
            pauseExecution = false;
        }
    }

    // ---- Script-Events -----------------------------------------------

    public ScriptNode setEventHandler( String event, ScriptNode handler ) {
        ScriptNode retval = ScriptNode.NULL;
        if ( event==null )
            return retval;
        EventEntry entry = events.get( event );
        if ( entry==null ) {
            System.out.println( "Script: unknown event '"+event+"'" );
            return retval;
        } else {
            retval = entry.handler;
            entry.handler = handler;
        }
        return retval;
    }

    public ScriptNode removeEventHandler( String event ) {
        return setEventHandler( event, ScriptNode.NULL );
    }

    public synchronized boolean evalEventHandler( String event ) {
        boolean retval = false;

        if ( event!=null ) {
            EventEntry entry = events.get( event );
            if ( entry!=null ) {
                boolean _stopExecution = stopExecution;
                boolean _pauseExecution = pauseExecution;
                boolean _stepMode = stepMode;
                boolean _stepExecution = stepExecution;

                try {
                    stopExecution = false;
                    pauseExecution = false;
                    stepMode = false;
                    stepExecution = false;

                    retval = true;

                    if ( DEBUG )
                        System.out.println( "Executing event '"+event
                                            +"': "+entry.handler );
                    entry.handler.eval();
                } catch ( Exception e ) {
                } finally {
                    stopExecution = _stopExecution;
                    pauseExecution = _pauseExecution;
                    stepMode = _stepMode;
                    stepExecution = _stepExecution;
                }
            }
        }

        return retval;
    }

    // ---- Model-Change-Events ---------------------------------------

    public void addModelEventHandler( Model model, ScriptNode handler ) {
        if ( DEBUG )
            System.out.println( "addModelEventHandler: "+model.getName()
                                +" -> "+handler );
        modelEvents.addHandler( model, handler );
    }

    public void removeModelEventHandler( Model model ) {
        if ( DEBUG )
            System.out.println( "removeModelEventHandler: "+model.getName() );
        modelEvents.removeHandler( model );
    }

    public void removeModelEventHandlers() {
        modelEvents.clear();
    }
    
    public void dispatchModelEvents() {
        LinkedList events = modelEvents.getEvents();
        if ( events!=null ) {
            Iterator i = events.iterator();
            while ( i.hasNext() ) {
                ModelEventItem ei = (ModelEventItem)i.next();
                if ( DEBUG )
                    System.out.println( "dispatchModelEvents: "
                                        +ei.entry.model.getName()
                                        +" -> "+ei.entry.handler );
                ei.entry.handler.eval();
                ei.entry.event = null;
            }
        }
    }

    // ----------------------------------------------------------------

    public void stop() {
        stopExecution = true;
    }

    public boolean stopped() {
        return stopExecution;
    }

    public void pause( boolean p ) {
        pauseExecution = p;
    }

    public boolean paused() {
        return pauseExecution;
    }

    public void setStepMode( boolean p ) {
        stepExecution = stepMode = p;
    }

    public boolean isStepMode() {
        return stepExecution = stepMode;
    }

    public boolean holdInStepMode() {
        return stepExecution;
    }

    public void resumeStepMode() {
        stepExecution = false;
    }

    public LocalVarStack getStack() {
        return stack;
    }
    
    public VarTable getVars() {
        return vars;
    }

    public ModelTable getModels() {
        return models;
    }

    public void setDocument( Document doc ) {
        if ( models!=null )
            models.setDocument( doc );
    }

    public String toString() {
        return script.toString();
    }
}

class EventEntry {
    public String event;
    public ScriptNode handler;

    public EventEntry( String name ) {
        event = name;
        handler = ScriptNode.NULL;
    }

    public int hashCode() {
        return event.hashCode();
    }
}

class EventTable {
    private Hashtable table = new Hashtable();

    public void put( EventEntry entry ) {
        if ( entry!=null )
            table.put( entry.event, entry );
    }

    public EventEntry get( String name ) {
        return (EventEntry)table.get( name );
    }
}

class ModelEventEntry {
    public Model model;
    public ScriptNode handler;
    public ModelEventItem event;

    public ModelEventEntry( Model model ) {
        this.model = model;
        handler = ScriptNode.NULL;
    }

    public int hashCode() {
        return model.getName().hashCode();
    }
}

class ModelEventItem {
    public ModelEventEntry entry;

    public ModelEventItem( ModelEventEntry entry ) {
        this.entry = entry;
    }
}

class ModelEventTable implements Observer {
    private Hashtable table = new Hashtable();
    private LinkedList events = null;

    public synchronized void clear() {
        Enumeration i = table.elements();
        while ( i.hasMoreElements() ) {
            ModelEventEntry e = (ModelEventEntry)i.nextElement();
            e.model.deleteObserver( this );
        }

        table = new Hashtable();
        events = null;
    }
    
    public synchronized void addHandler( Model model, ScriptNode handler ) {
        ModelEventEntry e = get( model );
        if ( e==null ) {
            e = new ModelEventEntry( model );
            table.put( model.getName(), e );
            model.addObserver( this );
        }
        e.handler = handler;
    }

    public synchronized void removeHandler( Model model ) {
        ModelEventEntry e = get( model );
        if ( e!=null ) {
            e.model.deleteObserver( this );
            e.handler = ScriptNode.NULL;
            table.remove( model.getName() );
        }
    }

    protected ModelEventEntry get( Model model ) {
        return (ModelEventEntry)table.get( model.getName() );
    }

    public synchronized void update( Observable o, Object arg ) {
        try {
            ModelEventEntry e = get( (Model)o );
            if ( e.event==null ) {
                e.event = new ModelEventItem( e );
                if ( events==null )
                    events = new LinkedList();
                events.add( e.event );
            }
        } catch ( Exception ex ) {
        }
    }

    public synchronized LinkedList getEvents() {
        LinkedList e = events;
        events = null;
        return e;
    }
}
