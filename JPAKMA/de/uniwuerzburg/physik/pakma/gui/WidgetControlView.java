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

public class WidgetControlView extends View {
    protected WidgetPanel panel;
    protected View view;
    protected JTable table;
    protected WidgetTableModel data;
    protected JToolBar toolbar;
    protected SelectionWatcher sw;
    private SelectionManager sm;
    private boolean selectionLock = false;

    public WidgetControlView( View view ) {
        super( view.getDocument() );

        this.view = view;

        sm = view.getSelection();
        sw = new SelectionWatcher( sm );

        panel = (WidgetPanel)view.getAttribute( View.VIEW_ATTR_CANVAS );
        data = new WidgetTableModel( panel );
        table = new JTable( data );
        table.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        WidgetSelectionAction wsa = new WidgetSelectionAction();
        table.addMouseListener( wsa );
        table.getSelectionModel().addListSelectionListener( wsa );
        table.setDefaultEditor( Group.class, new GroupCellEditor() );

        Dimension dim = (new JCheckBox()).getPreferredSize();
        for ( int i=0; i<table.getModel().getColumnCount(); i++ ) {
            if ( data.getColumnClass( i )==Boolean.class ) {
                TableColumn column = table.getColumnModel().getColumn( i );
                column.setPreferredWidth( dim.width+10 );
            }
        }        
        
        JScrollPane scrollpane = new JScrollPane( table );
        setContentPane( new JPanel() );
        getContentPane().setLayout( new BorderLayout() );
        getContentPane().add( scrollpane, BorderLayout.CENTER );

        sw.updateSelection();
    }

    private class SelectionWatcher implements SelectionEventListener {
        private SelectionManager sm;

        public SelectionWatcher( SelectionManager sm ) {
            attachTo( sm );
        }

        protected void finalize() throws Throwable {
            super.finalize();
            attachTo( null );
        }

        public void attachTo( SelectionManager sm ) {
            if ( this.sm!=null )
                this.sm.removeListener( this );
            this.sm = sm;
            if ( this.sm!=null )
                this.sm.addListener( this );
        }
        
        public void selectionChanged( SelectionEvent event ) {
            updateSelection();
        }

        public void updateSelection() {
            try {
                selectionLock = true; // Aua, aua, aua, aua...
                ListSelectionModel lsm = table.getSelectionModel();
                Widget w = sm.getSelection();
                if ( w==null )
                    lsm.clearSelection();
                else {
                    w = w.getInnermostWidget();
                    for ( int i=0; i<data.getRowCount(); i++ ) {
                        Widget wx = data.get( i );
                        if ( w==wx )
                            lsm.addSelectionInterval( i, i );
                    }
                }
            } finally {
                selectionLock = false;
            }
        }
    }
    
    class WidgetSelectionAction extends MouseAdapter
        implements ListSelectionListener {
        private Widget selected = null;

        public void valueChanged( ListSelectionEvent e ) {
            if ( e.getValueIsAdjusting() || selectionLock )
                return;

            if ( !panel.isDesignMode() )
                return;

            ListSelectionModel lsm = (ListSelectionModel)e.getSource();
            if ( !lsm.isSelectionEmpty() ) {
                int selectedRow = lsm.getMinSelectionIndex();
                selected = data.get( selectedRow );
                // das ausgew�hlte Objekt markieren
                boolean oldSelLock = selectionLock; // Aua, aua, aua, aua...
                try {
                    selectionLock = true;
                    sw.attachTo( null );
                    sm.clearSelection();
                    if ( selected!=null )
                        sm.addToSelection( selected.getModel() );
                    sw.attachTo( sm );
                } finally {
                    selectionLock = oldSelLock;
                }
            } else
                selected = null;
        }

        public void mousePressed( MouseEvent e ) {
            boolean right_btn = (e.getModifiers()&MouseEvent.BUTTON3_MASK)!=0;
            if ( selected!=null && (right_btn || e.isPopupTrigger()) ) {
                JPopupMenu m = selected.getContextMenu();
                if ( m!=null )
                    m.show( table, e.getX(), e.getY() );
            }
        }
    }

    class GroupCellEditor extends DefaultCellEditor {
        public GroupCellEditor() {
            super( new JComboBox() );
        }
        
        public Component getTableCellEditorComponent( JTable table,
                                                      Object value,
                                                      boolean isSelected,
                                                      int row,
                                                      int column ) {
            String name = value.toString();
            GroupList groups = new GroupList( view.getDocument() );
            Widget w = (Widget)((WidgetTableModel)table.getModel()).get( row );
            JComboBox cb = new GroupComboBox( w );
            cb.addItem( LocalizedStrings.get( "-none-" ) );
            Vector v = groups.getGroups();
            if ( v!=null ) {
                for ( int i=0; i<v.size(); i++ ) {
                    Group g = (Group)v.get( i );
                    cb.addItem( g );
                    if ( name.equals( g.getName() ) )
                         cb.setSelectedIndex( cb.getItemCount()-1 );
                }
            }
            return cb;
        }

        public boolean stopCellEditing() {
            ((WidgetTableModel)table.getModel()).updateGroups();
            return super.stopCellEditing();
        }
        
        class GroupComboBox extends JComboBox {
            private WidgetModel model;

            public GroupComboBox( Widget w ) {
                model = w.getModel();
            }

            public void setSelectedIndex( int idx ) {
                super.setSelectedIndex( idx );
                Object sel = getItemAt( idx );
                for ( int i=1; i<getItemCount(); i++ ) {
                    Object o = getItemAt( i );
                    if ( o instanceof Group ) {
                        Group g = (Group)o;
                        if ( g==sel ) {
                            if ( !g.hasModel( model ) )
                                g.addModel( model );
                        } else
                            g.removeModel( model );
                    }
                }
            }
        }
    }
}

class WidgetTableModel extends AbstractTableModel
    implements PanelEventListener  {
    private WidgetPanel panel;
    private WidgetGroupRelation groups;
    private Vector widgets;

    public WidgetTableModel( WidgetPanel p ) {
        this.panel = p;
        groups = new WidgetGroupRelation( panel.getDocument() );
        widgets = rebuild( panel );
        p.addChangeListener( this );
    }

    public void panelChangeEvent( PanelEvent e ) {
        if ( !(e.getObject() instanceof WidgetDecorator) ) {
            widgets = rebuild( panel );
            fireTableStructureChanged();
        }
    }

    protected void finalize() throws Throwable {
        super.finalize();
        if ( panel!=null )
            panel.removeChangeListener( this );
    }

    protected Vector rebuild( WidgetPanel panel ) {
        Document doc = panel.getDocument();
        Iterator i = doc.getIterator();

        SortedSet sortedKeys = new TreeSet( new NumericStringComparator() );
        while ( i.hasNext() ) {
            String key = i.next().toString();
            Model m = doc.get( key );
            if ( m!=null && m instanceof WidgetModel ) {
                WidgetModel wm = (WidgetModel)m;
                Widget w = panel.getWidget( wm );
                if ( w!=null )
                    sortedKeys.add( wm.getName() );
            }
        }

        i = sortedKeys.iterator();
        Vector widgets = new Vector();
        while ( i.hasNext() ) {
            String key = (String)i.next();
            WidgetModel wm = (WidgetModel)panel.getDocument().get( key );
            widgets.add( panel.getWidget( wm ) );
        }

        return widgets;
    }

    public int getColumnCount() {
        return 4;
    }

    public int getRowCount() {
        return widgets.size();
    }

    public Widget get( int i ) {
        if ( i>=0 && i<widgets.size() )
            return (Widget)widgets.get( i );
        else
            return null;
    }

    public Object getValueAt( int row, int col ) {
        if ( widgets.size()>0 ) {
            Widget w = (Widget)widgets.get( row );
            WidgetModel wm = w.getModel();
            switch ( col ) {
                case 0:
                    return w.getName();
                case 1:
                    return new Boolean( wm.getInt( WidgetModel.ATTR_HIDDEN )==0 );
                case 2:
                    return new Boolean( wm.getInt( WidgetModel.ATTR_LOCKED )!=0 );
                case 3:
                    Group g = groups.getGroup( w );
                    return g!=null?g.getName():LocalizedStrings.get( "-none-" );
            }
        }
        return null;
    }

    public void setValueAt( Object value, int row, int col ) {
        if ( widgets.size()>0 ) {
            Widget w = (Widget)widgets.get( row );
            WidgetModel wm = w.getModel();
            switch( col ) {
                case 1:
                    if ( ((Boolean)value).booleanValue() )
                        wm.remove( WidgetModel.ATTR_HIDDEN );
                    else
                        wm.setInt( WidgetModel.ATTR_HIDDEN, 1 );
                    break;
                case 2:
                    if ( ((Boolean)value).booleanValue() )
                        wm.setInt( WidgetModel.ATTR_LOCKED, 1 );
                    else
                        wm.remove( WidgetModel.ATTR_LOCKED );
                    break;
            }
        }
    }

    public String getColumnName( int col ) {
        switch( col ) {
            case 0:
                return LocalizedStrings.get( "Object" );
            case 1:
                return LocalizedStrings.get( "visible" );
            case 2:
                return LocalizedStrings.get( "locked" );
            case 3:
                return LocalizedStrings.get( "Group" );
        }
        return "";
    }

    public Class getColumnClass( int col ) {
        switch ( col ) {
            case 0: return String.class;
            case 1: return Boolean.class;
            case 2: return Boolean.class;
            case 3: return Group.class;
            default: return String.class;
        }
    }

    public boolean isCellEditable( int row, int col ) {
        return col>0 && col<4;
    }

    public void updateGroups() {
        groups.groupChangeEvent( null );
    }
    
    private static class NumericStringComparator implements Comparator {
        public int compare( Object o1, Object o2 ) {
            String s1 = o1.toString();
            String s2 = o2.toString();
            int l1 = s1.length();
            int l2 = s2.length();

            int i1 = s1.length()-1;
            while ( i1>=0 && isNumeric( s1.charAt( i1 ) ) )
                --i1;
            int i2 = s2.length()-1;
            while ( i2>=0 && isNumeric( s2.charAt( i2 ) ) )
                --i2;
            if ( i1==i2 ) {
                int cmp = s1.substring( 0, i1+1 ).compareTo( s2.substring( 0, i2+1 ) );
                if ( cmp==0 ) {
                    try {
                        int n1 = Integer.parseInt( s1.substring( i1+1 ) );
                        int n2 = Integer.parseInt( s2.substring( i2+1 ) );
                        if ( n1<n2 )
                            cmp = -1;
                        else if ( n1==n2 )
                            cmp = 0;
                        else
                            cmp = 1;
                    } catch ( Exception e ) {
                        cmp = s1.compareTo( s2 );
                    }
                }
                return cmp;
            } else
                return s1.compareTo( s2 );
        }

        protected final static boolean isNumeric( char ch ) {
            return ch>='0' && ch<='9';
        }

        public boolean equals( Object o ) {
            return o==this;
        }
    }
    
    class WidgetGroupRelation implements GroupEventListener {
        private Document doc;
        private GroupList groupList;
        private Hashtable groups = new Hashtable();

        public WidgetGroupRelation( Document doc ) {
            this.doc = doc;
            groupList = new GroupList( doc );
            groupList.addChangeListener( this );
        }

        protected void updateRelations() {
            Vector v = groupList.getGroups();
            groups = new Hashtable();
            for ( int i=0; i<v.size(); i++ ) {
                Group g = (Group)v.get( i );
                Iterator it = g.getModel().getIterator();
                while ( it.hasNext() ) {
                    String key = (String)it.next();
                    groups.put( key, g );
                }
            }
        }

        public void groupChangeEvent( GroupEvent event ) {
            updateRelations();
            fireTableStructureChanged();
        }

        public Group getGroup( String widgetName ) {
            return (Group)groups.get( widgetName );
        }

        public Group getGroup( Widget widget ) {
            return widget!=null?getGroup( widget.getName() ):null;
        }
    }
}
