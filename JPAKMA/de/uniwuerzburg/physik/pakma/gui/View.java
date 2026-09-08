package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.awt.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.util.LocalizedStrings;


/**
 * Describe class <code>View</code> here.
 *
 * @version $Revision: 1.27 $
 * @see Observer
 **/
public abstract class View extends JPanel implements Observer, PASCLEventListener {
    public final static String VIEW_ATTR_TOOL = "tool";
    public final static String VIEW_ATTR_CANVAS = "canvas";
    public final static String VIEW_ATTR_CLIPBOARD = "clipboard";
    public final static String VIEW_ATTR_SELECTION = "selection";
    
    private boolean presentation;
    private JToolBar toolbar = null;
    private JToolBar buttonbar = null;
    protected Hashtable attributes;
    protected CommandProcessor cmdproc;
    protected Document doc;
    protected Container pane = null;
    protected View parent = null;

    public View( View parent, Document doc, boolean presentationMode ) {
        this.parent = parent;
        presentation = presentationMode;
        attributes = new Hashtable();
        cmdproc = new CommandProcessor();
        setLayout( new BorderLayout() );
        attachDocument( doc );
    }

    public View( Document doc, boolean presentationMode ) {
        this( null, doc, presentationMode );
    }
    
    public View( Document doc ) {
        this( null, doc, true );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        setDocument( null );
    }

    protected synchronized void attachDocument( Document doc ) {
        if ( this.doc!=null )
            this.doc.deleteObserver( this );
        this.doc = doc;
        if ( this.doc!=null )
            this.doc.addObserver( this );
    }

    public void setDocument( Document doc ) {
        attachDocument( doc );
    }

    /**
     * Unterst�tzung f�r Mehrsprachenunterst�tzung. Der Methodenaufruf
     * <code>LT("string")</code> ist eine bequeme Kurzform von
     * <code>LocalizedStrings.get("string")</code>.
     **/
    public final static String LT( String text ) {
        return LocalizedStrings.get( text );
    }

    public Document getDocument() {
        return doc;
    }

    public void setAttribute( String key, Object value ) {
        if ( value==null )
            attributes.remove( key );
        else
            attributes.put( key, value );
    }

    public Object getAttribute( String key ) {
        return attributes.get( key );
    }

    public void execute( Command cmd ) {
        cmdproc.execute( cmd );
    }

    public CommandProcessor getCommandProcessor() {
        return cmdproc;
    }

    public void setButtonBar( JToolBar buttonbar ) {
        if ( this.buttonbar!=null )
            remove( this.buttonbar );
        if ( buttonbar!=null ) {
            buttonbar.setOrientation( ToolBar.HORIZONTAL );
            add( buttonbar, BorderLayout.NORTH );
            buttonbar.repaint();
        }        
        this.buttonbar = buttonbar;
    }

    public void setToolBar( JToolBar toolbar ) {
        if ( this.toolbar!=null )
            remove( this.toolbar );
        if ( toolbar!=null ) {
            toolbar.setOrientation( ToolBar.VERTICAL );
            add( toolbar, BorderLayout.WEST );
            toolbar.repaint();
        }
        this.toolbar = toolbar;
    }

    public void setContentPane( Container pane ) {
        add( pane, BorderLayout.CENTER );
        this.pane = pane;
    }

    public Container getContentPane() {
        return pane;
    }

    public View getCurrentView() {
        return this;
    }

    public Iterator getSubViews() {
        return null;
    }

    public void setPresentationMode( boolean mode ) {
        presentation = mode;
        Iterator i = getSubViews();
        if ( i!=null )
            while ( i.hasNext() )
                ((View)i.next()).setPresentationMode( mode );
    }

    public boolean isPresentationMode() {
        return presentation;
    }

    public void update( Observable o, Object arg ) {
    }

    private Widget getSelectedWidget() {
        SelectionManager sm = getSelection();
        if ( sm!=null ) {
            // das muss dringend ueberarbeitet werden: die Selection ist
            // derzeit eigentlich entweder ein WidgetModifier oder
            // es koennte auch eine Widget-Gruppe sein...
            Widget w = sm.getSelection();
            return w;
        }
        return null;
    }

    public SelectionManager getSelection() {
        SelectionManager sm = (SelectionManager)getAttribute( VIEW_ATTR_SELECTION );
        if ( sm==null ) {
            WidgetPanel wp = (WidgetPanel)getAttribute( VIEW_ATTR_CANVAS );
            if ( wp==null )
                return null;
            sm = new SelectionManager( wp );
            setAttribute( VIEW_ATTR_SELECTION, sm );
        }
        return sm;
    }

    public void copyToPasteboard() {
    }

    public void cutToPasteboard() {
        Widget w = getSelectedWidget();
        if ( w==null )
            return;
        Command cmd = new CutWidgetCommand( this, w.getModel() );
        getCommandProcessor().execute( cmd );
    }

    public void pasteFromPasteboard() {
    }

    public void undoOperation() {
        getCommandProcessor().undo();
        repaint();
    }

    public void redoOperation() {
        getCommandProcessor().redo();
        repaint();
    }

    public boolean isCopyToPasteboardEnabled() {
        return getSelectedWidget()!=null;
    }

    public boolean isCutToPasteboardEnabled() {
        return getSelectedWidget()!=null;
    }

    public boolean isPasteFromPasteboardEnabled() {
        Object o = getAttribute( VIEW_ATTR_CLIPBOARD );
        return o!=null && (o instanceof WidgetModel); 
    }

    public boolean isUndoOperationEnabled() {
        return cmdproc.undoCount()>0;
    }

    public boolean isRedoOperationEnabled() {
        return cmdproc.redoCount()>0;
    }    
    
    public void runtimeExecEvent( PASCLEvent event ) {}
    public void runtimePrintEvent( PASCLEvent event ) {}
    public void runtimeEvent( PASCLEvent event ) {}
    public void compileEvent( PASCLEvent event ) {}
}
