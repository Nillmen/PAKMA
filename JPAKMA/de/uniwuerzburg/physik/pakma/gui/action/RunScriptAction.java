package de.uniwuerzburg.physik.pakma.gui.action;

import java.util.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;
import de.uniwuerzburg.physik.pakma.pme.*;


public class RunScriptAction extends ActionStrategy {
    public final static int ACTION_RUN = 0;
    public final static int ACTION_PAUSE = 1;
    public final static int ACTION_STOP = 2;
    private int action = ACTION_RUN;

    public RunScriptAction( int action ) {
        this.action = action;
    }

    public void actionPerformed( ActionEvent e ) {        
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            if ( action==ACTION_RUN ) {
                if ( isRunning( b.getView() ) )
                    runScript( b.getView(), ACTION_STOP );
                else
                    runScript( b.getView(), ACTION_RUN );
            } else
                runScript( b.getView() );
        }
    }

    public void runScript( View view ) {
        runScript( view, action );
    }

    /* Ziemlich verwurstet diese Methode. Eigentlich sollte sie nur das
     * Document als Argument haben, aber es passiert hier einfach zu viel,
     * was nicht zusammengehoert: das Setzen des Interpreter-Listeners zum
     * Beispiel. Unschoen, sehr unschoen. Irgendwann mal ausputzen.
     *
     * Mal abgesehen davon ist die Methode etwas "vermurkst" :-)
     */
    public static void runScript( View view, int action ) {
        if ( view==null )
            return;
        
        Document doc = view.getDocument();

        if ( action==ACTION_RUN )
            createScript( doc );
        Model model = doc.get( ScriptView.MODEL_SCRIPT );
        
        if ( model!=null ) {
            Object source = model.get( ScriptView.ATTR_SCRIPT );
            PASCLInterpreter interpreter = (PASCLInterpreter)Application.getAttribute( "interpreter" );
            switch ( action ) {
                case ACTION_PAUSE:
                    if ( interpreter!=null ) {
                        if ( interpreter.isStepMode() )
                            interpreter.leaveStepMode();
                        else
                            interpreter.enterStepMode();
                    }
                    /*
                     if ( interpreter!=null ) {
                         if ( interpreter.isPaused() )
                             interpreter.resume();
                         else
                             interpreter.pause();
                     }
                     */
                    break;
                case ACTION_STOP:
                    if ( interpreter!=null && interpreter.isRunning() ) {
                        interpreter.stop();
                    }
                    break;
                default:
                    if ( interpreter==null || !interpreter.isRunning() ) {
                        interpreter = new PASCLInterpreter( doc );
                        Application.setAttribute( "interpreter", interpreter );
                        attachListener( view, interpreter );
                        interpreter.setOutputPanel( (WidgetPanel)view.getAttribute( "animationpanel" ) );
                        if ( interpreter.compile( source.toString() ) )
                            interpreter.execute();
                    }
                    break;
            }
        }
    }

    public static boolean isRunning( View view ) {
        PASCLInterpreter interpreter = (PASCLInterpreter)Application.getAttribute( "interpreter" );
        return interpreter!=null && interpreter.isRunning();
    }
    
    public static void createScript( Document doc ) {
        WidgetModel sm = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( sm==null || sm.getBoolean( SettingsModel.ATTR_AUTO_SCRIPT, true ) ) {
            PMScriptGenerator gen = new PMScriptGenerator( doc );
            String script = gen.generateScript();
            Model m = doc.get( ScriptView.MODEL_SCRIPT );
            if ( m==null )
                doc.put( m = new WidgetModel( doc, ScriptView.MODEL_SCRIPT ) );
            m.put( ScriptView.ATTR_SCRIPT, script );
        }
    }

    protected static void attachListener( View v, PASCLInterpreter ip ) {
        if ( v instanceof PASCLEventListener )
            ip.addEventListener( v );

        Iterator i = v.getSubViews();
        if ( i!=null ) {
            while ( i.hasNext() ) {
                Object o = i.next();
                if ( o instanceof View )
                    ((View)o).setAttribute( "interpreter", ip );
                if ( o instanceof PASCLEventListener )
                    ip.addEventListener( (PASCLEventListener)o );
            }
        }
    }
}
