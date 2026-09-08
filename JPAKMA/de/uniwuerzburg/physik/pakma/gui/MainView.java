package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.io.*;
import java.awt.*;
import java.awt.event.*;
import java.security.*;
import javax.swing.*;
import javax.swing.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;
import de.uniwuerzburg.physik.pakma.measle.*;
import de.uniwuerzburg.physik.pakma.svg.SVGRenderer;


public class MainView extends View {
    private View currentView = null;
    private Vector views;
    private PMView pmView = null;
    private GraphView graphView = null;
    private ScriptView scriptView = null;
    private Vector dsgnButtons = new Vector();
    private AbstractButton runButton;
    private AbstractButton pauseButton;
    private AbstractButton presentationModeButton;
    //private AbstractButton genScriptButton;
    private AbstractButton fontButton;
    private AbstractButton compileButton;
    private ViewAction copyAction;
    private ViewAction cutAction;
    private ViewAction pasteAction;
    private ViewAction redoAction;
    private ViewAction undoAction;
    private ViewAction fontAction;
    private ViewAction compileAction;
    private SnapshotAction snapshotAction = null;
    private JTabbedPane tabbedPane;

    public MainView( Document doc ) {
        this( doc, true );
    }

    public MainView( Document doc, boolean presentation ) {
        super( doc, presentation );

        View v;
        tabbedPane = new JTabbedPane( JTabbedPane.TOP );
        views = new Vector();

        tabbedPane.addChangeListener( new TabListener() );

        views.add( v = graphView = new GraphView( this, doc, presentation ) );
        tabbedPane.addTab( LT( "Animation" ),
                           new ResourceIcon( "images/graphview.gif" ),
                           v,
                           LT( "Graphical representation" ) );
        tabbedPane.setSelectedIndex( 0 );
        setAttribute( "animationpanel", v.getAttribute( View.VIEW_ATTR_CANVAS ) );

        views.add( v = pmView = new PMView( this, doc, presentation ) );
        tabbedPane.addTab( LT( "Model" ),
                           new ResourceIcon( "images/modelview.gif" ),
                           v,
                           LT( "Physical model" ) );

        views.add( v = scriptView = new ScriptView( this, doc, presentation ) );
        tabbedPane.addTab( LT( "Script" ),
                           new ResourceIcon( "images/scriptview.gif" ),
                           v,
                           LT( "PASCL script" ) );

        setContentPane( tabbedPane );

        setButtonBar( createButtonBar() );
        updateButtons();
        updateEditorMode();
    }

    protected JToolBar createButtonBar() {
        AbstractButton b;
        ToolBar toolbar = new ToolBar( this );

        if ( Application.getApplication().getParam( "player" )!=null )
            toolbar.setVisible( false );
        
        dsgnButtons.clear();

        if ( !Application.isApplet() ) {
            b = toolbar.addButton( "images/exit.gif", new ExitAction() );
            b.setToolTipText( LT( "Closes this application" ) );
            toolbar.addSeparator();
        }

        b = toolbar.addButton( "images/locked.gif", new ModeAction() );
        b.setToolTipText( LT( "Toggle presentation/design mode" ) );
        b.setSelectedIcon( new ResourceIcon( "images/unlocked.gif" ) );
        presentationModeButton = b;        

        toolbar.addSeparator();
        b = toolbar.addButton( "images/new.gif", new CreateDocumentAction() );
        b.setToolTipText( LT( "Create new project" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/load.gif", new LoadDocumentAction() );
        b.setToolTipText( LT( "Open existing project" ) );
        b = toolbar.addButton( "images/save.gif", new SaveDocumentAction() );
        b.setToolTipText( LT( "Save current project" ) );
        dsgnButtons.add( b );

        toolbar.addSeparator();
        b = toolbar.addButton( "images/ed_Compile.gif" );
        b.addActionListener( compileAction = new TBCompileAction( b ) );
        b.setToolTipText( LT( "Compile" ) );
        dsgnButtons.add( compileButton = b );
        b = toolbar.addButton( "images/prjoptions.gif",
                               new ProjectOptionsAction() );
        b.setToolTipText( LT( "Change project options" ) );
        dsgnButtons.add( b );
        if ( !Application.isApplet() ) {
            b = toolbar.addButton( "images/measlesetup.gif" );
            b.addActionListener( new MeasleSetupAction( b ) );
            b.setToolTipText( LT( "Setup measurement sources" ) );
        }
        if ( Application.getApplication().getParams().getProperty( "debug" )!=null ) {
            b = toolbar.addButton( "images/inspect.gif", new InspectorAction() );
            b.setToolTipText( LT( "Run object inspector" ) );
            dsgnButtons.add( b );
        }
        b = toolbar.addButton( "images/eventlog.gif", new EventViewAction() );
        b.setToolTipText( LT( "Open event log" ) );
        dsgnButtons.add( b );
        if ( SnapshotAction.isAvailable() ) {
            b = toolbar.addButton( "images/snapshot.gif" );
            b.addActionListener( snapshotAction = new SnapshotAction( b ) );
            b.setToolTipText( LT( "Take a SVG snapshot of the visible panel" ) );
        }
        b = toolbar.addButton( "images/ed_Font.gif" );
        b.addActionListener( fontAction = new TBFontAction( b ) );
        b.setToolTipText( LT( "Choose display font" ) );
        dsgnButtons.add( fontButton = b );
        
        toolbar.addSeparator();
        b = toolbar.addButton( "images/run.gif",
                      new RunScriptAction( RunScriptAction.ACTION_RUN ) );
        b.setToolTipText( LT( "Run script" ) );
        runButton = b;
        b = toolbar.addButton( "images/pause.gif",
                      new RunScriptAction( RunScriptAction.ACTION_PAUSE ) );
        b.setToolTipText( LT( "Pause script" ) );
        pauseButton = b;
        pauseButton.setEnabled( false );

        toolbar.addSeparator();
        b = toolbar.addButton( "images/ed_Copy.gif" );
        b.addActionListener( copyAction = new TBCopyAction( b ) );
        b.setToolTipText( LT( "Copy selection to clipboard" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/ed_Cut.gif" );
        b.addActionListener( cutAction = new TBCutAction( b ) );
        b.setToolTipText( LT( "Cut selection to clipboard" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/ed_Paste.gif" );
        b.addActionListener( pasteAction = new TBPasteAction( b ) );
        b.setToolTipText( LT( "Paste clipboard content" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/ed_Undo.gif" );
        b.addActionListener( undoAction = new TBUndoAction( b ) );
        b.setToolTipText( LT( "Undo changes" ) );
        dsgnButtons.add( b );
        b = toolbar.addButton( "images/ed_Redo.gif" );
        b.addActionListener( redoAction = new TBRedoAction( b ) );
        b.setToolTipText( LT( "Redo last undo" ) );
        dsgnButtons.add( b );

        toolbar.addSeparator();
        b = toolbar.addButton( "images/help.gif", new HelpAction() );
        b.setToolTipText( LT( "Show help" ) );

        setPresentationMode( isPresentationMode() );
        return toolbar;
    }

    // quick'n'dirty... leider... nicht unbedingt meine Vorstellung von
    // sinnvollem GUI-Design, aber was soll's...
    public void updateButtons() {
        if ( copyAction==null )
            return;
        ChangeEvent e = new ChangeEvent( tabbedPane );
        copyAction.stateChanged( e );
        cutAction.stateChanged( e );
        pasteAction.stateChanged( e );
        if ( snapshotAction!=null )
            snapshotAction.stateChanged( e );
        if ( currentView!=null && (currentView instanceof ScriptView) ) {
            fontButton.setVisible( !isPresentationMode() );
            compileButton.setVisible( !isPresentationMode() );
        } else {
            fontButton.setVisible( false );
            compileButton.setVisible( false );
        }
    }

    private Observer settingsObserver = null;
    private Model settingsModel = null;

    public void update( Observable o, Object arg ) {
        if ( arg==null || ((Model)arg).getName()==SettingsModel.MODEL_SETTINGS ) {
            Model sm = (Model)doc.get( SettingsModel.MODEL_SETTINGS );
            if ( sm!=settingsModel )
                setSettingsModel( sm );
        }
    }

    private class SettingsObserver implements Observer {
        public void update( Observable o, Object arg ) {
            if ( scriptView==null )
                return;
            updateEditorMode();
            updateModelDisplayMode();
        }
    }

    private void updateModelDisplayMode() {
        WidgetModel sm = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( sm==null || !sm.getBoolean( SettingsModel.ATTR_MODEL_IN_ANIMATION, false ) ) {
            graphView.setDisplayAll( false );
        } else {
            graphView.setDisplayAll( true );
        }
    }

    private void updateEditorMode() {
        WidgetModel sm = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( sm==null || sm.getBoolean( SettingsModel.ATTR_AUTO_SCRIPT, true ) ) {
            scriptView.setRestrictedMode( true );
            tabbedPane.setEnabledAt( 1, true );
            //genScriptButton.setVisible( false );
        } else {
            scriptView.setRestrictedMode( false );
            tabbedPane.setEnabledAt( 1, false );
            //genScriptButton.setVisible( true );
        }
    }
    
    private void setSettingsModel( Model m ) {
        if ( settingsObserver!=null && settingsModel!=null ) {
            settingsModel.deleteObserver( settingsObserver );
        }
        if ( m!=null ) {
            settingsObserver = new SettingsObserver();
            m.addObserver( settingsObserver );
        } else {
            settingsObserver = null;
        }
        updateEditorMode();
        boolean settingsHaveChanged = settingsModel!=m;
        settingsModel = m;

        // Autostartprojekt? Ein bissl quick'n'dirty ;-)
        if ( settingsHaveChanged && settingsModel!=null ) {
            PASCLInterpreter interpreter = (PASCLInterpreter)Application.getAttribute( "interpreter" );
            if ( interpreter!=null && interpreter.isRunning() ) {
                interpreter.stop();
                try {
                    wait( 100 );
                } catch ( Exception e ) {
                }
            }
            try {
                WidgetModel wm = (WidgetModel)settingsModel;
                boolean run = wm.getBoolean( SettingsModel.ATTR_AUTO_START, false );
                if ( run )
                    runButton.doClick();
            } catch ( Exception ex ) {
            }
        }
    }
    
    public void setPresentationMode( boolean mode ) {
        super.setPresentationMode( mode );
        for ( int i=0; i<dsgnButtons.size(); i++ ) {
            AbstractButton b = (AbstractButton)dsgnButtons.get( i );
            b.setVisible( !mode );
        }
        if ( views!=null ) {
            for ( int i=0; i<views.size(); i++ )
                ((View)views.get( i )).setPresentationMode( mode );
        }
        presentationModeButton.setSelected( isPresentationMode() );
    }

    public Iterator getSubViews() {
        return views==null?super.getSubViews():views.iterator();
    }

    public View getCurrentView() {
        return currentView==null?this:currentView;
    }

    public void runtimeExecEvent( PASCLEvent event ) {
        switch ( event.getID() ) {
        case PASCLEvent.RUNTIME_START_EVENT:
            if ( runButton!=null )
                runButton.setIcon( new ResourceIcon( "images/stop.gif" ) );
            if ( pauseButton!=null )
                pauseButton.setEnabled( true );
            break;
        case PASCLEvent.RUNTIME_STOP_EVENT:
            if ( runButton!=null )
                runButton.setIcon( new ResourceIcon( "images/run.gif" ) );
            if ( pauseButton!=null )
                pauseButton.setEnabled( false );
            break;
        case PASCLEvent.RUNTIME_PAUSE_EVENT:
            if ( pauseButton!=null )
                pauseButton.setIcon( new ResourceIcon( "images/paused.gif" ) );
            break;
        case PASCLEvent.RUNTIME_RESUME_EVENT:
            if ( pauseButton!=null )
                pauseButton.setIcon( new ResourceIcon( "images/pause.gif" ) );
            break;
        }
    }

    class TabListener implements ChangeListener {
        public void stateChanged( ChangeEvent e ) {
            JTabbedPane source = (JTabbedPane)e.getSource();
            currentView = (View)source.getSelectedComponent();
            updateButtons();
        }
    }
}

class ViewAction extends ActionStrategy implements ChangeListener {
    private AbstractButton btn;
    
    public ViewAction( AbstractButton btn ) {
        this.btn = btn;
    }
    
    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView().getCurrentView();
            doAction( v );
        }
    }

    public void stateChanged( ChangeEvent e ) {
        JTabbedPane source = (JTabbedPane)e.getSource();
        View currentView = (View)source.getSelectedComponent();
        btn.setEnabled( isFunctionEnabled( currentView ) );
    }

    protected void doAction( View v ) {
    }
    
    protected boolean isFunctionEnabled( View v ) {
        return false;
    }
}

class TBCutAction extends ViewAction {
    public TBCutAction( AbstractButton btn ) {
        super( btn );
    }
    
    protected void doAction( View v ) {
        v.cutToPasteboard();
    }

    protected boolean isFunctionEnabled( View v ) {
        return v.isCutToPasteboardEnabled();
    }
}

class TBCopyAction extends ViewAction {
    public TBCopyAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        v.copyToPasteboard();
    }

    protected boolean isFunctionEnabled( View v ) {
        return v.isCopyToPasteboardEnabled();
    }
}

class TBPasteAction extends ViewAction {
    public TBPasteAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        v.pasteFromPasteboard();
    }

    protected boolean isFunctionEnabled( View v ) {
        return v.isPasteFromPasteboardEnabled();
    }
}

class TBUndoAction extends ViewAction {
    public TBUndoAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        v.undoOperation();
    }

    protected boolean isFunctionEnabled( View v ) {
        return v.isUndoOperationEnabled();
    }
}

class TBRedoAction extends ViewAction {
    public TBRedoAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        v.redoOperation();
    }

    protected boolean isFunctionEnabled( View v ) {
        return v.isRedoOperationEnabled();
    }
}

class TBFontAction extends ViewAction {
    public TBFontAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        if ( v instanceof ScriptView ) {
            ((ScriptView)v).fontOperation();
        }
    }

    protected boolean isFunctionEnabled( View v ) {
        return true;
    }
}

class TBCompileAction extends ViewAction {
    public TBCompileAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        if ( v instanceof ScriptView ) {
            ((ScriptView)v).compileOperation();
        }
    }

    protected boolean isFunctionEnabled( View v ) {
        return true;
    }
}

class MeasleSetupAction extends ViewAction {
    public MeasleSetupAction( AbstractButton btn ) {
        super( btn );
    }

    protected void doAction( View v ) {
        JFrame frame = new MeasleControlCenter( v.getDocument() );
        frame.show();
    }

    protected boolean isFunctionEnabled( View v ) {
        return true;
    }
}

class SnapshotAction extends FileAction implements ChangeListener {
    private boolean available;
    private AbstractButton btn;

    public SnapshotAction( AbstractButton btn ) {
        this.btn = btn;
        available = isAvailable();
    }

    public void actionPerformed( ActionEvent e ) {
        if ( e.getSource() instanceof ToolBarButton ) {
            ToolBarButton b = (ToolBarButton)e.getSource();
            View v = b.getView().getCurrentView();
            SVGRenderer svg = new SVGRenderer();
            Component comp = (Component)v.getAttribute( View.VIEW_ATTR_CANVAS );
            //>> boolean aa = Application.getApplication().getParam( "noantialias", null )==null;
            if ( comp!=null && (comp instanceof WidgetPanel) ) {
                Application.setAttribute( "graph:nobuffer", new Boolean( true ) );
                try {
                    //>> ((WidgetPanel)comp).setAntiAliased( false );
                    comp.paint( svg.getGraphicsContext() );
                    //>> ((WidgetPanel)comp).setAntiAliased( aa );
                } catch ( Exception pe ) {
                    System.err.println( "SVG Error: exception while painting on SVG context" ); 
                }
                Application.setAttribute( "graph:nobuffer", null );
                try {
                    File f = getOutputFile( "SVG file (*.svg)|svg" );
                    svg.stream( new FileOutputStream( f ) );
                } catch ( Exception ex ) {
                }
            }
        }
    }

    public void stateChanged( ChangeEvent e ) {
        JTabbedPane source = (JTabbedPane)e.getSource();
        View currentView = (View)source.getSelectedComponent();
        btn.setVisible( isFunctionEnabled( currentView ) );
    }

    protected boolean isFunctionEnabled( View v ) {
        if ( !available )
            return false;
        Component comp = (Component)v.getAttribute( View.VIEW_ATTR_CANVAS );
        return comp!=null && (comp instanceof WidgetPanel);
    }

    public static boolean isAvailable() {
        try {
            ClassLoader cl = ClassLoader.getSystemClassLoader();
            cl.loadClass( "org.apache.batik.svggen.SVGGraphics2D" );
        } catch ( ClassNotFoundException e ) {
            return false;
        } catch ( AccessControlException e2 ) {
            return false;
        }
        return true;
    }
}
