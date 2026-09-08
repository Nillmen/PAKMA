package de.uniwuerzburg.physik.pakma.pme.script;

import java.io.*;
import java.util.*;

import de.uniwuerzburg.physik.pakma.gui.widget.WidgetPanel;
import de.uniwuerzburg.physik.pakma.model.*;

public class PASCLInterpreter implements PASCLCompileEventListener {
    private final static boolean DEBUG = false;
    public final static String NOTIFY_SCRIPT_START = "pascl:start";
    public final static String NOTIFY_SCRIPT_PAUSE = "pascl:pause";
    public final static String NOTIFY_SCRIPT_RESUME = "pascl:resume";
    public final static String NOTIFY_SCRIPT_STOP = "pascl:stop";
    public final static String NOTIFY_SCRIPT_EVENT = "pascl:event";
    public final static int PAUSE_ON_TIMED = 0;
    public final static int PAUSE_AT_STATEMENT = 1;
    private Vector eventListener = new Vector();
    private WidgetPanel outputPanel = null;
    protected BuiltInFunctions bif = null;
    protected Script script = null;
    protected Document doc;
    protected ScriptThread thread = null;
    protected int pauseMode = PAUSE_ON_TIMED;

    public PASCLInterpreter() {
        this( null );
    }

    public PASCLInterpreter( Document doc ) {
        this.doc = doc;
    }

    protected BuiltInFunctions createBuiltInFunctionTable() {
        return new WidgetFunctions( this );
    }

    public BuiltInFunctions getBuiltInFunctions() {
        return bif;
    }

    public Document getDocument() {
        return doc;
    }

    public boolean compile( File file ) throws FileNotFoundException {
        return compile( new FileReader( file ) );
    }

    public boolean compile( String source ) {
        return compile( new StringReader( source ) );
    }

    protected boolean compile( Reader rd ) {
        boolean mod = doc!=null?doc.isModified():false;
        PASCLScanner s;
        PASCLParser p;

        bif = createBuiltInFunctionTable();

        fireEvent( new PASCLEvent( this,
                                   PASCLEvent.COMPILE_START_EVENT,
                                   "Compilation started" ) );

        try {
            s = new PASCLScanner( rd );
            p = new PASCLParser( this, s );
            p.addEventListener( this );
            script = p.parse();
            script.setDocument( doc );
            if ( DEBUG )
                System.out.println( "Script: "+script.toString() );
        } catch ( Exception e ) {
            script = null;
            e.printStackTrace();
            fireEvent( new PASCLEvent( this,
                                       PASCLEvent.COMPILE_ERROR_EVENT,
                                       "Read error: "+e.getMessage() ) );
            return false;
        } finally {
            if ( doc!=null )
                doc.setModified( mod );
        }

        fireEvent( new PASCLEvent( this,
                                   PASCLEvent.COMPILE_STOP_EVENT,
                                   "Compilation finished" ) );

        return p.getErrorCount()==0;
    }

    public boolean execute() {
        if ( script==null || isRunning() )
            return false;
        else {
            fireEvent( new PASCLEvent( this,
                                       PASCLEvent.RUNTIME_START_EVENT,
                                       "Execution started" ) );
            thread = new ScriptThread();
            thread.setPriority( (Thread.NORM_PRIORITY+Thread.MAX_PRIORITY)/2 );
            thread.start();
            return true;
        }
    }

    public void stop() {
        if ( thread!=null ) {
            script.stop();
            thread.interrupt();
            thread = null;
        }
    }

    public synchronized boolean isRunning() {
        return thread!=null && thread.isRunning();
    }

    public synchronized void pause() {
        if ( isRunning() )
            script.pause( true );
    }

    public synchronized void resume() {
        if ( isPaused() ) {
            script.pause( false );
            thread.interrupt();
        }
    }

    public synchronized void enterStepMode() {
        script.setStepMode( true );
    }

    public synchronized void resumeStepMode() {
        script.resumeStepMode();
    }
    
    public synchronized void leaveStepMode() {
        script.setStepMode( false );
        script.resumeStepMode();
    }

    public boolean isStepMode() {
        return script.isStepMode();
    }
    
    public synchronized boolean isPaused() {
        return isRunning() && (script.paused() || script.isStepMode());
    }

    public Script getScript() {
        return script;
    }

    public void addEventListener( PASCLEventListener l ) {
        if ( eventListener==null )
            eventListener = new Vector();
        if ( !eventListener.contains( l ) )
            eventListener.add( l );
    }

    public void removeEventListener( PASCLEventListener l ) {
        eventListener.remove( l );
    }

    protected void fireEvent( PASCLEvent e ) {
        NotificationCenter.sharedCenter().publish( this, NOTIFY_SCRIPT_EVENT, e );
        if ( script!=null ) {
            switch ( e.getID() ) {
                case PASCLEvent.RUNTIME_START_EVENT:
                    NotificationCenter.sharedCenter().publish( this, NOTIFY_SCRIPT_START, null );
                    break;
                case PASCLEvent.RUNTIME_STOP_EVENT:
                    NotificationCenter.sharedCenter().publish( this, NOTIFY_SCRIPT_STOP, null );
                    script.evalEventHandler( Script.EXIT_EVENT );
                    break;
                case PASCLEvent.RUNTIME_PAUSE_EVENT:
                    NotificationCenter.sharedCenter().publish( this, NOTIFY_SCRIPT_PAUSE, null );
                    script.evalEventHandler( Script.PAUSE_EVENT );
                    break;
                case PASCLEvent.RUNTIME_RESUME_EVENT:
                    NotificationCenter.sharedCenter().publish( this, NOTIFY_SCRIPT_RESUME, null );
                    script.evalEventHandler( Script.RESUME_EVENT );
                    break;
            }
        }
        Enumeration i = eventListener.elements();
        while ( i.hasMoreElements() ) {
            PASCLEventListener l = (PASCLEventListener)i.nextElement();
            switch ( e.getID() ) {
                case PASCLEvent.COMPILE_START_EVENT:
                case PASCLEvent.COMPILE_STOP_EVENT:
                case PASCLEvent.COMPILE_ERROR_EVENT:
                case PASCLEvent.COMPILE_WARNING_EVENT:
                    l.compileEvent( e );
                    break;
                case PASCLEvent.RUNTIME_ERROR_EVENT:
                case PASCLEvent.RUNTIME_WARNING_EVENT:
                    l.runtimeEvent( e );
                    break;
                case PASCLEvent.RUNTIME_START_EVENT:
                    l.runtimeExecEvent( e );
                    break;
                case PASCLEvent.RUNTIME_STOP_EVENT:
                    l.runtimeExecEvent( e );
                    break;
                case PASCLEvent.RUNTIME_PAUSE_EVENT:
                    l.runtimeExecEvent( e );
                    break;
                case PASCLEvent.RUNTIME_RESUME_EVENT:
                    l.runtimeExecEvent( e );
                    break;
                case PASCLEvent.RUNTIME_PRINT_EVENT:
                case PASCLEvent.RUNTIME_PRINTLN_EVENT:
                    l.runtimePrintEvent( e );
                    break;
            }
        }
    }

    public void compileEvent( PASCLEvent e ) {
        fireEvent( e );
    }

    public void printConsole( String s ) {
        if ( eventListener.isEmpty() )
            System.out.print( s );
        else
            fireEvent( new PASCLEvent( this,
                                       PASCLEvent.RUNTIME_PRINT_EVENT,
                                       s ) );
    }

    public void printlnConsole( String s ) {
        if ( eventListener.isEmpty() )
            System.out.println( s );
        else
            fireEvent( new PASCLEvent( this,
                                       PASCLEvent.RUNTIME_PRINTLN_EVENT,
                                       s ) );
    }

    class ScriptThread extends Thread {
        private boolean running = false;

        public boolean isRunning() {
            return running;
        }

        public void run() {
            running = true;
            boolean mod = doc.isModified();
            doc.enterAsyncNotifications();
            try {
                if ( script!=null ) {
                    script.reset();
                    script.eval();
                }
            } catch( ExecutionStoppedException s ) {
                fireEvent( new PASCLEvent( this,
                                           PASCLEvent.RUNTIME_WARNING_EVENT,
                                           "Execution stopped prematurely" ) );
            } catch( Exception e ) {
                String msg;
                if ( e.getMessage()==null )
                    msg = "";
                else
                    msg = ": "+e.getMessage();
                fireEvent( new PASCLEvent( this,
                                           PASCLEvent.RUNTIME_ERROR_EVENT,
                                           "Fatal runtime error"+msg ) );
                e.printStackTrace();
            } finally {
                doc.leaveAsyncNotifications();
                doc.setModified( mod );
                fireEvent( new PASCLEvent( this,
                                           PASCLEvent.RUNTIME_STOP_EVENT,
                                           "Execution terminated" ) );
                if ( script!=null )
                    script.removeModelEventHandlers();
                // Vielleicht keine schlechte Idee, hier den GC laufen
                // zu lassen. Vor dem Run w�re zwar noch besser, f�hrt
                // aber zu einer kurzen Verz�gerung, die sich bei der
                // Bedienung unangenehm anf�hlt
                System.gc();
                running = false;
            }
        }
    }

    // ----------------------------------------------------------------

    protected long timeStep = 0;

    public long getTimestamp() {
        return System.currentTimeMillis();
    }

    public long getTimestep() {
        return timeStep;
    }

    public void setTimestep( long step ) {
        this.timeStep = step;
    }

    // ----------------------------------------------------------------

    public void setOutputPanel( WidgetPanel panel ) {
        this.outputPanel = panel;
    }

    public WidgetPanel getOutputPanel() {
        return outputPanel;
    }
}
