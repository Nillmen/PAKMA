package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.io.StringWriter;

import java.awt.*;
import java.awt.event.*;
import java.net.*;

import javax.swing.*;
import javax.swing.text.*;
import javax.swing.event.*;
import javax.swing.undo.*;
import javax.swing.border.*;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;
import de.uniwuerzburg.physik.pakma.pme.*;

public class ScriptView extends View implements ModelAccessEventListener {
    public final static String MODEL_SCRIPT = "__SCRIPT__";
    public final static String ATTR_SCRIPT = "text";

    private JTextPane textPane = null;
    private JTabbedPane scriptTabPane = null;
    private ScriptExtensionsEditor extensions = null;
    private JToolBar toolbar = null;
    private MessageList msgList;
    private LineNumberList lineList;
    private DefaultStyledDocument dsd;
    private Model model = null;
    private Object text = null;

    // Stringpuffer fuer Console-Messages
    private StringWriter consLine = new StringWriter();

    protected FontAction fontAction;
    protected CutAction cutAction;
    protected CopyAction copyAction;
    protected PasteAction pasteAction;
    protected UndoAction undoAction;
    protected RedoAction redoAction;
    protected UndoManager undo;
    protected CompileAction compileAction;

    public ScriptView( View parent, de.uniwuerzburg.physik.pakma.model.Document doc,
                       boolean presentation ) {
        super( parent, doc, presentation );

        fontAction = new FontAction();
        cutAction = new CutAction();
        copyAction = new CopyAction();
        pasteAction = new PasteAction();
        undoAction = new UndoAction();
        redoAction = new RedoAction();
        undo = new UndoManager();
        compileAction = new CompileAction();

        // Create the document for the text area.
        dsd = new DefaultStyledDocument();

        // Create the text pane and configure it.
        textPane = new JTextPane( dsd );
        textPane.setMargin( new Insets( 5, 5, 5, 5 ) );
        textPane.setFont( new Font( "Monospaced",
                                    java.awt.Font.PLAIN, 12 ) );
        textPane.setText( "" );

        scriptTabPane = new JTabbedPane();
        JPanel p = new JPanel();
        p.setLayout( new BorderLayout() );
        p.add( textPane, BorderLayout.CENTER );
        lineList = new LineNumberList( textPane );
        p.add( lineList, BorderLayout.WEST );

        JScrollPane scrollPane = new JScrollPane( p );
        scrollPane.setPreferredSize( new Dimension( 600, 450 ) );

        scriptTabPane.addTab( "Script", scrollPane );
        
        extensions = new ScriptExtensionsEditor( doc );
        scriptTabPane.addTab( "Extensions", extensions );
        
        msgList = new MessageList();
        msgList.addListSelectionListener( new msgSelectionAction() );
        JScrollPane msgScrollPane = new JScrollPane( msgList );

        JSplitPane splitPane = new JSplitPane( JSplitPane.VERTICAL_SPLIT,
                                               /*scrollPane*/scriptTabPane, msgScrollPane );
        splitPane.setOneTouchExpandable( true );
        splitPane.setResizeWeight( 0.85 );

        // Add the components to the frame.
//        setButtonBar( toolbar = createToolBar() );
        setContentPane( splitPane );

//          // Set up the menu bar.
//          JMenuBar mb = new JMenuBar();
//          mb.add( createEditMenu() );
//          setJMenuBar( mb );

        // Start watching for undoable edits and caret changes.
        dsd.addUndoableEditListener( new MyUndoableEditListener() );
        textPane.addCaretListener( new MyCaretListener() );

        setText( doc.get( MODEL_SCRIPT ) );
        saveText();
    }

    public void copyToPasteboard() {
        copyAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void cutToPasteboard() {
        cutAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void pasteFromPasteboard() {
        pasteAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void undoOperation() {
        undoAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void redoOperation() {
        redoAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public boolean isCopyToPasteboardEnabled() {
        return copyAction.isEnabled();
    }

    public boolean isCutToPasteboardEnabled() {
        return cutAction.isEnabled();
    }

    public boolean isPasteFromPasteboardEnabled() {
        return pasteAction.isEnabled();
    }

    public boolean isUndoOperationEnabled() {
        return undoAction.isEnabled();
    }

    public boolean isRedoOperationEnabled() {
        return redoAction.isEnabled();
    }    

    public void compileOperation() {
        compileAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void fontOperation() {
        fontAction.actionPerformed( new ActionEvent( textPane, ActionEvent.ACTION_PERFORMED, null ) );
    }

    public void setRestrictedMode( boolean b ) {
        if ( isPresentationMode() || textPane==null || scriptTabPane==null )
            return;
        if ( b ) {
            textPane.setEnabled( false );
            scriptTabPane.setEnabledAt( 1, true );
        } else {
            textPane.setEnabled( true );
            scriptTabPane.setEnabledAt( 1, false );
        }
    }
    
    protected static JPanel createSubPanel( String text ) {
        JPanel p = new JPanel();
        p.setBorder( new TitledBorder( LT( text ) ) );
        p.setLayout( new GridBagLayout() );
        return p;
    }

    public void setPresentationMode( boolean mode ) {
        super.setPresentationMode( mode );
        if ( toolbar!=null )
            toolbar.setVisible( !mode );
        textPane.setEditable( !mode );
    }

    private int accessEventNesting = 0;

    // wird immer dann aufgerufen, wenn auf das Skript-Model
    // zugegriffen wird. Das ist die angezeigte Stelle, um den Inhalt
    // des Editierfensters in das Model zur�ckzuschreiben, sozusagen
    // ein "deliver on demand" ;-)
    public void modelAccessEvent( ModelAccessEvent e ) {
        if ( e.getID()==ModelAccessEvent.GET_EVENT ) {
            // da im nachfolgenden model.put() die update()-Methode
            // ausgeloest wird, in der wiederum GET-Zugriffe auf das
            // Model ausgefuehrt werden, mu� der indirekt-rekursive
            // Aufruf verhindert werden.
            if ( accessEventNesting==0 ) {
                accessEventNesting++;
                try {
                    e.getModel().put( ATTR_SCRIPT, getText() );
                } finally {
                    accessEventNesting--;
                }
            }
        }
    }

    public void update( Observable o, Object arg ) {
        // irgendwie kommt sich das Access-Event mit dem update() hier
        // ins Gehege... inzwischen ist die Geschichte schon ziemlich
        // vergurkt und man sollte mal das ganze neu aufziehen... aber
        // der schnelle Fix per Rekursionsverhueterli funktioniert auch
        accessEventNesting++;
        try {
            Model model = doc.get( MODEL_SCRIPT );
            if ( o==doc || o==null ) {
                if ( model!=this.model || model==null )
                    setText( model );
            } else if ( model!=null && text!=model.get( ATTR_SCRIPT ) ) {
                text = model.get( ATTR_SCRIPT );
                setText( text==null?"":text.toString() );
            }

            if ( o==doc && arg==null )
                extensions.update();
        } finally {
            accessEventNesting--;
        }
    }

    public String getText() {
        return textPane.getText();
    }

    public void setText( Model model ) {
        if ( this.model!=null ) {
            this.model.deleteObserver( this );
            this.model.removeAccessListener( this );
        }
        this.model = model;

        if ( model==null ) {
            doc.put( model = new Model( doc, MODEL_SCRIPT ) );
            model.put( ATTR_SCRIPT, "" );
        }
        text = model.get( ATTR_SCRIPT );
        setText( text==null?"":text.toString() );
        model.addObserver( this );
        model.addAccessListener( this );
    }

    protected void setText( String text ) {
        if ( text!=textPane.getText() )
            textPane.setText( text==null?"":text );
    }

    protected void saveText() {
        if ( doc!=null ) {
            Model m = doc.get( MODEL_SCRIPT );
            if ( m==null ) {
                String text = getText();
                m = new Model( getDocument(), MODEL_SCRIPT );
                getDocument().put( m );
                m.put( ATTR_SCRIPT, text );
                setText( m );
            } else {
                m.put( ATTR_SCRIPT, getText() );
            }
        }
    }

    public JToolBar createToolBar() {
        JToolBar toolBar = new ToolBar( this );

        toolBar.setFloatable( false );
        toolBar.add( new ToolBarPushButton( cutAction ) );
        toolBar.add( new ToolBarPushButton( copyAction ) );
        toolBar.add( new ToolBarPushButton( pasteAction ) );
        toolBar.add( new JToolBar.Separator() );
        toolBar.add( new ToolBarPushButton( fontAction ) );
        toolBar.add( new JToolBar.Separator() );
        toolBar.add( new ToolBarPushButton( compileAction ) );
        toolBar.add( new JToolBar.Separator() );
        toolBar.add( new ToolBarPushButton( undoAction ) );
        toolBar.add( new ToolBarPushButton( redoAction ) );

        return toolBar;
    }

    protected JMenu createEditMenu() {
        JMenu menu = new JMenu( "Edit" );
        JMenuItem i;

        menu.setMnemonic( KeyEvent.VK_B );
        menu.add( i = new JMenuItem( undoAction ) ); i.setIcon( null );
        menu.add( i = new JMenuItem( redoAction ) ); i.setIcon( null );
        menu.addSeparator();
        menu.add( i = new JMenuItem( cutAction ) ); i.setIcon( null );
        menu.add( i = new JMenuItem( copyAction ) ); i.setIcon( null );
        menu.add( i = new JMenuItem( pasteAction ) ); i.setIcon( null );

        return menu;
    }

    // This one listens for edits that can be undone.
    protected class MyUndoableEditListener
        implements UndoableEditListener {
        public void undoableEditHappened( UndoableEditEvent e ) {
            // Remember the edit and update the menus.
            undo.addEdit( e.getEdit() );
            undoAction.updateUndoState();
            redoAction.updateRedoState();
        }
    }

    protected class MyCaretListener implements CaretListener {
        public void caretUpdate( CaretEvent e ) {
            // Get the location in the text.
            int dot = e.getDot();
            int mark = e.getMark();
            if ( dot != mark ) {
                cutAction.setEnabled( true );
                copyAction.setEnabled( true );
            } else {
                cutAction.setEnabled( false );
                copyAction.setEnabled( false );
            }
            if ( parent instanceof MainView )
                ((MainView)parent).updateButtons();
        }
    }

    class UndoAction extends AbstractAction {
        public UndoAction() {
            super( LT( "Undo" ), new ResourceIcon( "images/ed_Undo.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Undo" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_U ) );
            setEnabled( false );
        }

        public void actionPerformed( ActionEvent e ) {
            try {
                undo.undo();
            } catch ( CannotUndoException ex ) {
                //System.out.println( "Unable to undo: " + ex );
                //ex.printStackTrace();
            }
            updateUndoState();
            redoAction.updateRedoState();
        }

        protected void updateUndoState() {
            setEnabled( undo.canUndo() );
            if ( parent instanceof MainView )
                ((MainView)parent).updateButtons();
        }
    }

    class RedoAction extends AbstractAction {
        public RedoAction() {
            super( LT( "Redo" ), new ResourceIcon( "images/ed_Redo.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Redo" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_R ) );
            setEnabled( false );
        }

        public void actionPerformed( ActionEvent e ) {
            try {
                undo.redo();
            } catch ( CannotRedoException ex ) {
                //System.out.println( "Unable to redo: " + ex );
                //ex.printStackTrace();
            }
            updateRedoState();
            undoAction.updateUndoState();
        }

        protected void updateRedoState() {
            setEnabled( undo.canRedo() );
            if ( parent instanceof MainView )
                ((MainView)parent).updateButtons();
        }
    }

    public class CutAction extends DefaultEditorKit.CutAction {
        public CutAction() {
            putValue( Action.NAME, LT( "Cut" ) );
            putValue( Action.SMALL_ICON,
                      new ResourceIcon( "images/ed_Cut.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Cut" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_T ) );
            setEnabled( false );
        }
    }

    public class CopyAction extends DefaultEditorKit.CopyAction {
        public CopyAction() {
            putValue( Action.NAME, LT( "Copy" ) );
            putValue( Action.SMALL_ICON,
                      new ResourceIcon( "images/ed_Copy.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Copy" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_C ) );
            setEnabled( false );
        }
    }

    public class PasteAction extends DefaultEditorKit.PasteAction {
        public PasteAction() {
            putValue( Action.NAME, LT( "Paste" ) );
            putValue( Action.SMALL_ICON,
                      new ResourceIcon( "images/ed_Paste.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Paste" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_P ) );
        }
    }

    public class FontAction extends AbstractAction {
        public FontAction() {
            super( LT( "Font..." ), new ResourceIcon( "images/ed_Font.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Choose display font" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_F ) );
        }

        public void actionPerformed( ActionEvent e ) {
            FontChooser wnd = new FontChooser( /*ScriptView.this*/null,
                                               LT( "Font" ), true );
            wnd.setFont( textPane.getFont() );
            wnd.pack();
            wnd.setVisible( true );
            textPane.setFont( wnd.getFont() );
            lineList.fontChanged();
            return;
        }
    }

    public class CompileAction extends AbstractAction {
        public CompileAction() {
            super( LT( "Compile" ),
                   new ResourceIcon( "images/ed_Compile.gif" ) );
            putValue( Action.SHORT_DESCRIPTION, LT( "Compile" ) );
            putValue( Action.MNEMONIC_KEY, new Integer( KeyEvent.VK_F6 ) );
        }

        public void actionPerformed( ActionEvent e ) {
            PASCLInterpreter i = new PASCLInterpreter( getDocument() );
            i.addEventListener( ScriptView.this );
            msgList.clear();
            createScript( getDocument() );
            i.compile( getText() );
        }

        public void createScript( de.uniwuerzburg.physik.pakma.model.Document doc ) {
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
    }

    // ----------------------------------------------------------------

    public void runtimeExecEvent( PASCLEvent event ) {
        switch ( event.getID() ) {
        case PASCLEvent.RUNTIME_START_EVENT:
            msgList.clear();
            consLine = new StringWriter();
            break;
        case PASCLEvent.RUNTIME_STOP_EVENT:
            if ( consLine.getBuffer().length()>0 ) {
                // ein "Fake-println"-Event zum flushen der consLine
                runtimePrintEvent( new PASCLEvent( this,
                                           PASCLEvent.RUNTIME_PRINTLN_EVENT,
                                           -1, -1, -1, "" ) );
            }
            // fall through!
        default:
            msgList.add( new InfoMsg( event.getMessage() ) );
            break;
        }
    }

    public void runtimeEvent( PASCLEvent event ) {
        switch ( event.getID() ) {
        case PASCLEvent.RUNTIME_ERROR_EVENT:
            msgList.add( new ErrorMsg( event.getMessage() ) );
            break;
        case PASCLEvent.RUNTIME_WARNING_EVENT:
            msgList.add( new WarnMsg( event.getMessage() ) );
            break;
        }
    }

    public void runtimePrintEvent( PASCLEvent event ) {
        consLine.write( event.getMessage() );
        if ( event.getID()==PASCLEvent.RUNTIME_PRINTLN_EVENT ) {
            msgList.add( new ConsoleMsg( consLine.toString() ) );
            consLine = new StringWriter();
        }
    }

    public void compileEvent( PASCLEvent event ) {
        switch ( event.getID() ) {
        case PASCLEvent.COMPILE_START_EVENT:
            msgList.clear();
            break;
        case PASCLEvent.COMPILE_ERROR_EVENT:
            msgList.add( new ErrorMsg( event.getSource(),
                                       event.getMessage(),
                                       event.getPos(),
                                       event.getRow(),
                                       event.getColumn() ) );
            break;
        case PASCLEvent.COMPILE_WARNING_EVENT:
            msgList.add( new WarnMsg( event.getSource(),
                                      event.getMessage(),
                                      event.getPos(),
                                      event.getRow(),
                                      event.getColumn() ) );
            break;
        }
    }

    // ----------------------------------------------------------------

    class msgSelectionAction implements ListSelectionListener {
        public void valueChanged( ListSelectionEvent e ) {
            if ( msgList.getSelectedValue() instanceof WarnMsg ) {
                WarnMsg m = (WarnMsg)msgList.getSelectedValue();
                if ( m!=null ) {
                    if ( m.getPos()>=0 ) {
                        textPane.setCaretPosition( (int)m.getPos() );
                        textPane.requestFocus();
                        lineList.setSelectedIndex( (int)m.getRow()-1 );
                    }
                }
            }
        }
    }
}

// ==============================================================

class MessageList extends JList {
    private DefaultListModel model;
    private boolean full = false;

    public MessageList() {
        setModel( model = new DefaultListModel() );
        setFont( new Font( "Monospaced",
                           java.awt.Font.PLAIN, 12 ) );
        setCellRenderer( new MessageCellRenderer() );
        setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
    }

    public void clear() {
        model.clear();
        full = false;
    }

    public synchronized void add( MsgItem msg ) {
        if ( !full && msg!=null ) {
            try {
                model.addElement( msg );
            } catch( Exception e ) {
                full = true;
            }
        }
    }
}

class MessageCellRenderer extends JLabel implements ListCellRenderer {
    private static ImageIcon emptyIcon = null;

    public MessageCellRenderer() {
        setOpaque( true );
        if ( emptyIcon==null )
            emptyIcon = new ResourceIcon( "images/li_empty.gif" );
    }

    public Component getListCellRendererComponent( JList list,
                                                   Object value,
                                                   int index,
                                                   boolean isSelected,
                                                   boolean cellHasFocus ) {
        setEnabled( list.isEnabled() );
        setFont( list.getFont() );
        setText( value.toString() );
        if ( value instanceof MsgItem ) {
            Icon i = ((MsgItem)value).getIcon();
            setIcon( i==null?emptyIcon:i );
        } else
            setIcon( emptyIcon );
        if ( isSelected ) {
            setBackground( list.getSelectionBackground() );
            setForeground( list.getSelectionForeground() );
        } else {
            setBackground( list.getBackground() );
            setForeground( list.getForeground() );
        }

        return this;
    }
}

// ==============================================================

class LineNumberList extends JList {
    private AbstractListModel model;
    private JTextPane editor;
    private int height = -1;

    public LineNumberList( JTextPane editor ) {
        this.editor = editor;
        setModel( model = new LineNumberListModel( editor ) );
        setBackground( editor.getBackground().darker() );
        setForeground( Color.black );
        setFont( new Font( "Monospaced", java.awt.Font.PLAIN, 12 ) );
        setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        setCellRenderer( new LineNumberRenderer() );
        // Border
        int top = 0;
        Insets i = editor.getInsets();
        if ( i!=null )
            top = i.top;
        setBorder( BorderFactory.createEmptyBorder( top, 2, 0, 2 ) );
    }

    public void fontChanged() {
        height = -1;
        repaint();
    }

    public void paint( Graphics g ) {
        if ( height<0 ) {
            FontMetrics fm = g.getFontMetrics( editor.getFont() );
            setFixedCellHeight( height = fm.getHeight() );
        }
        super.paint( g );
    }

    private class LineNumberListModel
        extends AbstractListModel
        implements DocumentListener {
        private JTextPane editor;
        private int lines = 1;

        public LineNumberListModel( JTextPane editor ) {
            this.editor = editor;
            editor.getDocument().addDocumentListener( this );
        }

        public int getSize() {
            return lines;
        }

        protected int countLines() {
            String text = editor.getText();
            int j, count = 0;

            for ( int i=0; (j=text.indexOf( '\n', i ))>=0; i=j+1 )
                count++;
            return count+1;
        }

        public Object getElementAt( int idx ) {
            return new Integer( idx+1 );
        }

        public void changedUpdate( DocumentEvent e ) {
        }

        public void insertUpdate( DocumentEvent e ) {
            updateLineCount();
        }

        public void removeUpdate( DocumentEvent e ) {
            updateLineCount();
        }

        protected void updateLineCount() {
            int oldLines = lines;
            lines = countLines();
            if ( lines<oldLines )
                fireIntervalRemoved( this, lines, oldLines );
            else if ( lines>oldLines )
                fireIntervalAdded( this, oldLines, lines );
        }
    }

    private class LineNumberRenderer extends JLabel
        implements ListCellRenderer {
        public LineNumberRenderer() {
            setOpaque( true );
            setHorizontalAlignment( SwingConstants.RIGHT );
        }

        public Component getListCellRendererComponent( JList list,
                                                       Object value,
                                                       int index,
                                                       boolean isSelected,
                                                       boolean hasFocus ) {
            setFont( list.getFont() );
            if ( isSelected ) {
                setBackground( list.getSelectionBackground() );
                setForeground( list.getSelectionForeground() );
            } else {
                setBackground( list.getBackground() );
                setForeground( list.getForeground() );
            }
            setText( value.toString() );
            return this;
        }
    }
}

// ==============================================================

abstract class MsgItem {
    private Object source;
    private String msg;
    private static Hashtable icons = new Hashtable();

    public MsgItem( String msg ) {
        this( null, msg );
    }

    public MsgItem( Object source, String msg ) {
        this.source = source;
        this.msg = msg;
    }

    public Object getSource() {
        return source;
    }

    public String getMessage() {
        return msg;
    }

    public String toString() {
        return msg;
    }

    public Icon getIcon() {
        Icon icon = (Icon)icons.get( getIconPath() );
        if ( icon==null ) {
            icon = new ResourceIcon( getIconPath() );
            if ( icon!=null )
                icons.put( getIconPath(), icon );
        }

        return icon;
    }

    protected String getIconPath() {
        return "images/li_empty.gif";
    }
}

class InfoMsg extends MsgItem {
    public InfoMsg( String msg ) {
        this( null, msg );
    }

    public InfoMsg( Object source, String msg ) {
        super( source, msg );
    }

    protected String getIconPath() {
        return "images/li_info.gif";
    }
}

class ConsoleMsg extends MsgItem {
    public ConsoleMsg( String msg ) {
        this( null, msg );
    }

    public ConsoleMsg( Object source, String msg ) {
        super( source, msg );
    }

    protected String getIconPath() {
        return "images/li_console.gif";
    }
}

class WarnMsg extends MsgItem {
    private long pos;
    private long row;
    private long col;

    public WarnMsg( Object source, String msg,
                    long pos, long row, long col ) {
        super( source, msg );
        this.pos = pos;
        this.row = row;
        this.col = col;
    }

    public WarnMsg( Object source, String msg ) {
        this( source, msg, -1, -1, -1 );
    }

    public WarnMsg( String msg ) {
        this( null, msg );
    }

    public long getPos() {
        return getSource()!=null?pos:-1;
    }

    public long getRow() {
        return row;
    }

    public long getCol() {
        return col;
    }

    public String toString() {
        String src = "";
        if ( getSource()!=null && (getSource() instanceof Token) ) {
            Object s = ((Token)getSource()).getSource();
            if ( s!=null && (s instanceof URL) )
                src = "["+(((URL)s).toString())+"] ";
        }
        if ( pos<0 )
            return src+super.toString();
        else
            return src+row+"/"+col+": "+getMessage();
    }

    protected String getIconPath() {
        return "images/li_warn.gif";
    }
}

class ErrorMsg extends WarnMsg {
    public ErrorMsg( Object source, String msg,
                     long pos, long row, long col ) {
        super( source, msg, pos, row, col );
    }

    public ErrorMsg( Object source, String msg ) {
        super( source, msg );
    }

    public ErrorMsg( String msg ) {
        this( null, msg );
    }

    protected String getIconPath() {
        return "images/li_error.gif";
    }
}

// -----------------------------------------------------------------------

class ScriptExtensionsEditor extends JTabbedPane {
    private de.uniwuerzburg.physik.pakma.model.Document doc = null;
    private JTextArea taSetup = null;
    private JTextArea taUpdate = null;
    private JTextArea taTidyup = null;
    private JTextArea taSubs = null;
    
    public ScriptExtensionsEditor( de.uniwuerzburg.physik.pakma.model.Document doc ) {
        this.doc = doc;

        JPanel p = new JPanel( new BorderLayout() );
        p.add( BorderLayout.CENTER,
               new JScrollPane( taSetup = new JTextArea(),
                                JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ) );
        addTab( "SetupAnimation", p );

        p = new JPanel( new BorderLayout() );
        p.add( BorderLayout.CENTER,
               new JScrollPane( taUpdate = new JTextArea(),
                                JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ) );
        addTab( "UpdateAnimation", p );

        p = new JPanel( new BorderLayout() );
        p.add( BorderLayout.CENTER,
               new JScrollPane( taTidyup = new JTextArea(),
                                JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ) );
        addTab( "TidyupAnimation", p );

        p = new JPanel( new BorderLayout() );
        p.add( BorderLayout.CENTER,
               new JScrollPane( taSubs = new JTextArea(),
                                JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
                                JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED ) );
        addTab( "Subroutines", p );

        Font f = new Font( "Monospaced", java.awt.Font.PLAIN, 12 );
        taSetup.setFont( f );
        taUpdate.setFont( f );
        taTidyup.setFont( f );
        taSubs.setFont( f );
        
        taSetup.addFocusListener( new FocusAdapter(){
            public void focusLost( FocusEvent e ) {
                saveExtension( taSetup, SettingsModel.ATTR_SETUP_SCRIPT );
            }} );
        taUpdate.addFocusListener( new FocusAdapter(){
            public void focusLost( FocusEvent e ) {
                saveExtension( taUpdate, SettingsModel.ATTR_UPDATE_SCRIPT );
            }} );
        taTidyup.addFocusListener( new FocusAdapter(){
            public void focusLost( FocusEvent e ) {
                saveExtension( taTidyup, SettingsModel.ATTR_TIDYUP_SCRIPT );
            }} );
        taSubs.addFocusListener( new FocusAdapter(){
            public void focusLost( FocusEvent e ) {
                saveExtension( taSubs, SettingsModel.ATTR_SUBS_SCRIPT );
            }} );
    }

    public void setDocument( de.uniwuerzburg.physik.pakma.model.Document doc ) {
        this.doc = doc;
        update();
    }
    
    public void update() {
        Model model = doc==null?null:doc.get( SettingsModel.MODEL_SETTINGS );
        if ( model!=null ) {
            WidgetModel sm = (WidgetModel)model;
            taSetup.setText( sm.getString( SettingsModel.ATTR_SETUP_SCRIPT, "" ) );
            taUpdate.setText( sm.getString( SettingsModel.ATTR_UPDATE_SCRIPT, "" ) );
            taTidyup.setText( sm.getString( SettingsModel.ATTR_TIDYUP_SCRIPT, "" ) );
            taSubs.setText( sm.getString( SettingsModel.ATTR_SUBS_SCRIPT, "" ) );
        } else {
            taSetup.setText( "" );
            taUpdate.setText( "" );
            taTidyup.setText( "" );
            taSubs.setText( "" );
        }
    }
    
    protected void saveExtension( JTextArea ta, String attr ) {
        WidgetModel sm = (WidgetModel)doc.get( SettingsModel.MODEL_SETTINGS );
        if ( sm==null ) {
            sm = new WidgetModel( doc );
            doc.put( sm );
        }
        String t = ta.getText();
        if ( t!=null ) {
            t = t.trim();
            if ( t.length()>0 )
                sm.setString( attr, t );
            else
                sm.remove( attr );
        } else
            sm.remove( attr );
    }
}
