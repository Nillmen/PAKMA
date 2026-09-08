package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.event.*;
import javax.swing.table.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

public class GroupFrame extends JFrame {
    public final static String FRAME_TITLE = "Group List";

    protected View view;

    public GroupFrame( WidgetPanel panel ) {
        this( panel, true );
    }

    public GroupFrame( WidgetPanel panel, boolean presentationMode ) {
        setTitle( LocalizedStrings.get( FRAME_TITLE ) );
        view = new GroupView( panel, presentationMode );
        getContentPane().setLayout( new BorderLayout() );
        getContentPane().add( view, BorderLayout.CENTER );
        setSize( 400, 200 );
        Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
        setLocation( (int)(screen.getWidth()-getWidth())/2,
                     (int)(screen.getHeight()-getHeight())/2 );
        setVisible( true );
        addWindowListener( new ExitListener() );
    }

    public void setDocument( Document doc ) {
        view.setDocument( doc );
    }

    protected class ExitListener extends WindowAdapter {
        public void windowClosing( WindowEvent event ) {
//             view.setDocument( null );
        }
    }
    
    public void setPresentationMode( boolean mode ) {
        view.setPresentationMode( mode );
    }
}

class GroupView extends View {
    protected WidgetPanel panel;
    protected JTable table;
    protected GroupTableModel data;
    protected JToolBar toolbar;
    protected JButton removeBtn;
    protected JButton addBtn;
    protected JButton upBtn;
    protected JButton downBtn;
    protected JPanel buttons;
    private AbstractGroup selected = null;

    public GroupView( WidgetPanel panel, boolean presentationMode ) {
        super( panel.getDocument(), presentationMode );
        this.panel = panel;

        data = new GroupTableModel( panel.getDocument() );
        table = new JTable( data );
        table.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        WidgetSelectionAction wsa = new WidgetSelectionAction();
        table.addMouseListener( wsa );
        table.getSelectionModel().addListSelectionListener( wsa );

        JScrollPane scrollpane = new JScrollPane( table );
        JPanel canvas = new JPanel();
        setContentPane( canvas );
        canvas.setLayout( new BorderLayout() );
        canvas.add( scrollpane, BorderLayout.CENTER );
        buttons = new JPanel();
        canvas.add( buttons, BorderLayout.SOUTH );
        buttons.setLayout( new FlowLayout() );

        addBtn = new JButton( "+" );
        buttons.add( addBtn );
        addBtn.addActionListener( new AddButtonListener() );

        removeBtn = new JButton( "-" );
        buttons.add( removeBtn );
        removeBtn.addActionListener( new RemoveButtonListener() );

        ActionListener upDown = new MoveUpDownButtonListener();
        upBtn = new JButton( "up" );
        buttons.add( upBtn );
        upBtn.addActionListener( upDown );
        downBtn = new JButton( "down" );
        buttons.add( downBtn );
        downBtn.addActionListener( upDown );
        
        setPresentationMode( isPresentationMode() );
    }

    public void setPresentationMode( boolean mode ) {
        super.setPresentationMode( mode );
//         addBtn.setEnabled( !mode );
//         removeBtn.setEnabled( !mode );
//         upBtn.setEnabled( !mode );
//         downBtn.setEnabled( !mode );
        buttons.setVisible( !mode );
        getContentPane().repaint();
    }

    class WidgetSelectionAction extends MouseAdapter
        implements ListSelectionListener {

        public void valueChanged( ListSelectionEvent e ) {
            if ( e.getValueIsAdjusting() )
                return;

            if ( !panel.isDesignMode() )
                return;

            ListSelectionModel lsm = (ListSelectionModel)e.getSource();
            if ( !lsm.isSelectionEmpty() ) {
                int selectedRow = lsm.getMinSelectionIndex();
                selected = data.get( selectedRow );
            } else
                selected = null;
            if ( !isPresentationMode() )
                removeBtn.setEnabled( selected!=null );
        }

        public void mouseClicked( MouseEvent e ) {
//             if ( selected!=null && e.getClickCount()==2 ) {
//                 JPopupMenu m = selected.getContextMenu();
//                 if ( m!=null )
//                     m.show( table, e.getX(), e.getY() );
//             }
        }
    }

    private class RemoveButtonListener implements ActionListener {
        public void actionPerformed( ActionEvent event ) {
            if ( getDocument()==null || selected==null )
                return;

            Model grps = getDocument().get( "groups" );
            if ( grps==null )
                return;

            Model grp = selected.getModel();
            String name = grp.getName();
            int i;
            getDocument().remove( grp );

            for ( i=0; i<Integer.MAX_VALUE; i++ ) {
                String key = String.valueOf( i );
                Object o = grps.get( key );
                if ( o==null ) {
                    i = -1;
                    break;
                }
                if ( name.equals( o.toString() ) )
                    break;
            }

            if ( i<0 )
                return;

            for ( ; i<Integer.MAX_VALUE; i++ ) {
                String key1 = String.valueOf( i );
                String key2 = String.valueOf( i+1 );
                Object o2 = grps.get( key2 );
                if ( o2==null ) {
                    grps.remove( key1 );
                    break;
                }
                grps.put( key1, o2 );
            }
        }
    }

    private class AddButtonListener implements ActionListener {
        public void actionPerformed( ActionEvent event ) {
            if ( getDocument()==null )
                return;

            Model grps = getDocument().get( "groups" );
            if ( grps==null ) {
                grps = new Model( getDocument(), "groups" );
                getDocument().put( grps );
            }

            for ( int i=0; i<Integer.MAX_VALUE; i++ ) {
                String idx = String.valueOf( i );
                Object o = grps.get( idx );
                if ( o==null ) {
                    String name = "group"+i;
                    Model grp = doc.get( name );
                    if ( grp==null ) {
                        grp = new Model( getDocument(), name );
                        grp.put( WidgetModel.ATTR_DISPLAY_NAME,
                                 LT( "Group #" )+i );
                        getDocument().put( grp );
                    }
                    grps.put( idx, new String( name ) );
                    break;
                }
            }
        }
    }

    private class MoveUpDownButtonListener implements ActionListener {
        public void actionPerformed( ActionEvent event ) {
            if ( getDocument()==null || selected==null )
                return;

            Model grps = getDocument().get( "groups" );
            if ( grps==null )
                return;

            int dn = 1;
            if ( event.getSource()==upBtn )
                dn = -1;

            AbstractGroup sel = selected;
            Model grpmodel = sel.getModel();
            String grpname = grpmodel!=null?grpmodel.getName():"";
            int n0 = -1;
            int max = data.getRowCount()-1;

            for ( int i=0; i<Integer.MAX_VALUE; i++ ) {
                String key = String.valueOf( i );
                Object o = grps.get( key );
                if ( o==null )
                    break;
                String name = o.toString();
                if ( name.equals( grpname ) ) {
                    n0 = i;
                    break;
                }
            }

            if ( n0<0 )
                return;

            int n1 = n0+dn;

            if ( n1<0 || n1>max )
                return;

            String key0 = String.valueOf( n0 );
            String key1 = String.valueOf( n1 );

            Object val0 = grps.get( key0 );
            Object val1 = grps.get( key1 );
            grps.put( key0, val1 );
            grps.put( key1, val0 );

            int i;
            String name = sel.getName();
            for ( i=0; i<data.getRowCount(); i++ ) {
                if ( name.equals( data.get( i ).getName() ) )
                    break;
            }
            ListSelectionModel ls = table.getSelectionModel();
            ls.setSelectionInterval( i, i );
        }
    }
}

class ModelGroup extends AbstractGroup {
    private Document doc = null; 

    public ModelGroup( Document doc ) {
        super( null );
        this.doc = doc;
    }
    
    public String getName() {
        return LocalizedStrings.get( "Model" );
    }

    public void setHidden( boolean b ) {
        super.setHidden( b );
        Integer h = new Integer( 1 );
        Iterator i = doc.getIterator();
        while ( i.hasNext() ) {
            Object name = i.next();
            Model m = doc.get( name );
            if ( m==null || !(m instanceof WidgetModel) )
                continue;
            Widget w = WidgetFactory.getPrototype( (WidgetModel)m ) ;
            if ( w instanceof PMWidget || w instanceof ConnectionWidgetBase ) {
                if ( b )
                    m.put( WidgetModel.ATTR_HIDDEN, h );
                else
                    m.remove( WidgetModel.ATTR_HIDDEN );
            }
        }
    }
    
    public void addModel( Model widget ) {
        if ( model!=null )
            model.put( widget.getName(), new Boolean( true ) );
    }
    
    public void removeModel( Model widget ) {
        if ( model!=null )
            model.remove( widget.getName() );
    }
    
    public boolean hasModel( Model widget ) {
        if ( model!=null )
            return model.get( widget.getName() )!=null;
        else
            return false;
    }
    
    public String toString() {
        return getName();
    }
}

class GroupTableModel extends AbstractTableModel
    implements DocumentAccessEventListener, ModelAccessEventListener {
    private Document doc;
    private Model model = null;
    private Vector groups;

    public GroupTableModel( Document doc ) {
        this.doc = doc;
        if ( doc!=null )
            doc.addAccessListener( this );
        hookToGroupsModel();
        groups = rebuild();
    }

    public void documentAccessEvent( DocumentAccessEvent e ) {
        if ( e.getID()!=DocumentAccessEvent.GET_EVENT ) {
            Model m = e.getModel();
            if ( m==null || "groups".equals( m.getName() ) ) {
                if ( model==null )
                    hookToGroupsModel();
                reload();
            }
        }
    }

    public void modelAccessEvent( ModelAccessEvent e ) {
        if ( e.getID()!=DocumentAccessEvent.GET_EVENT )
            reload();
    }

    protected synchronized void hookToGroupsModel() {
        if ( model!=null )
            model.removeAccessListener( this );
        model = doc.get( "groups" );
        if ( model!=null )
            model.addAccessListener( this );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        if ( doc!=null )
            doc.removeAccessListener( this );
        if ( model!=null )
            model.removeAccessListener( this );
    }

    protected Vector rebuild() {
        if ( doc==null )
            return null;
        
        Vector g = new Vector();
        g.add( new ModelGroup( doc ) );

        if ( model==null )
            return g;

        for ( int i=0; i<Integer.MAX_VALUE; i++ ) {
            String idx = String.valueOf( i );
            Object o = model.get( idx );
            if ( o==null )
                break;
            String key = o.toString();
            Model group =  doc.get( key );
            if ( group!=null )
                g.add( new Group( group ) );
        }

        return g;
    }

    public void reload() {
        groups = rebuild();
        fireTableStructureChanged();
    }

    public int getColumnCount() {
        return 2;
    }

    public int getRowCount() {
        return groups!=null?groups.size():0;
    }

    public AbstractGroup get( int i ) {
        if ( i>=0 && i<groups.size() )
            return (AbstractGroup)groups.get( i );
        else
            return null;
    }

    public Object getValueAt( int row, int col ) {
        if ( groups.size()>0 ) {
            AbstractGroup g = (AbstractGroup)groups.get( row );
            if ( col==0 )
                return g.getName();
            else if ( col==1 ) {
                return new Boolean( !g.isHidden() );
            } else
                return null;
        } else
            return null;
    }

    public void setValueAt( Object value, int row, int col ) {
        if ( groups.size()>0 ) {
            AbstractGroup g = (AbstractGroup)groups.get( row );
            if ( col==0 )
                g.setName( value.toString() );
            else
                g.setHidden( ! ((Boolean)value).booleanValue() );
        }
    }

    public String getColumnName( int col ) {
        if ( col==0 )
            return LocalizedStrings.get( "Group" );
        else
            return LocalizedStrings.get( "visible" );
    }

    public Class getColumnClass( int col ) {
        switch ( col ) {
        case 0: return String.class;
        case 1: return Boolean.class;
        default: return Object.class;
        }
    }

    public boolean isCellEditable( int row, int col ) {
        return col==1 || col==0;
    }
}
