package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;
import java.awt.*;
import javax.swing.*;
import javax.swing.event.*;
import javax.swing.table.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

public class InspectorView extends View {
    protected JTable modelTable;
    protected ModelTable modelData;
    protected JTable attribTable;
    protected JToolBar toolbar;
    protected Model currentModel = null;
    protected DocListener docListener = null;

    public InspectorView( Document doc ) {
        super( doc );

        modelData = new ModelTable( null );
        modelTable = new JTable( modelData );
        modelTable.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        modelTable.setBackground( new Color( 0xF0, 0xF0, 0xFF ) );
        modelTable.getSelectionModel()
            .addListSelectionListener( new ModelSelectionAction() );
        attribTable = new JTable( new ModelAttributesTable( null ) );
        attribTable.setSelectionMode( ListSelectionModel.SINGLE_SELECTION );
        attribTable.setDefaultRenderer( Color.class,
                     TableCellRendererFactory.createColorRenderer() );

        JSplitPane splitPane = new JSplitPane( JSplitPane.HORIZONTAL_SPLIT,
                                           new JScrollPane( modelTable ),
                                           new JScrollPane( attribTable ) );
        setContentPane( splitPane );
        splitPane.setDividerLocation( 140 );
        updateModels();
    }

    protected void finalize() throws Throwable {
        super.finalize();
        setDocument( null );
    }
    
    public void setDocument( Document doc ) {
        if ( docListener!=null ) {
            this.doc.removeAccessListener( docListener );
            docListener = null;
        }
        super.setDocument( doc );
        if ( doc!=null )
            doc.addAccessListener( docListener = new DocListener() );
        updateModels();
    }

    protected void setModel( Model model ) {
        if ( model!=currentModel ) {
            currentModel = model;
            attribTable.setModel( new ModelAttributesTable( currentModel ) );
            if ( currentModel==null || !doc.contains( currentModel ) ) {
                modelTable.clearSelection();
            } else {
                int idx = modelData.indexOf( currentModel.getName() );
                modelTable.setRowSelectionInterval( idx, idx );
            }
        }
    }

    public void update( Observable o, Object arg ) {
        super.update( o, arg );
        updateModels();
    }

    protected void updateModels() {
        if ( doc!=null ) {
            SortedSet keys = new TreeSet( doc.getKeys() );
            Iterator i = keys.iterator();
            Vector v = new Vector();

            while ( i.hasNext() ) {
                String key = (String)i.next();
                if ( !key.startsWith( WidgetModel.INTERNAL_PREFIX ) )
                    v.add( key );
            }
            // da das �ndern des TableModels ein SelectionEvent ausl�st, mu�
            // man sich den Zustand vorher sichern...
            Model prevModel = currentModel;
            modelTable.setModel( modelData = new ModelTable( v ) );
            setModel( prevModel );
        } else {
            modelTable.setModel( modelData = new ModelTable( null ) );
            setModel( null );
        }
    }

    class DocListener implements DocumentAccessEventListener {
        public void documentAccessEvent( DocumentAccessEvent e ) {
            switch ( e.getID() ) {
                case AccessEvent.CREATE_EVENT:
                case AccessEvent.REMOVE_EVENT:
                    if ( modelData!=null )
                        modelData.fireTableStructureChanged();
                    break;
            }
        }
    }
    
    class ModelSelectionAction implements ListSelectionListener {
        public void valueChanged( ListSelectionEvent e ) {
            if ( e.getValueIsAdjusting() )
                return;

            ListSelectionModel lsm = (ListSelectionModel)e.getSource();
            if ( lsm.isSelectionEmpty() )
                setModel( null );
            else {
                int selectedRow = lsm.getMinSelectionIndex();
                Object key = modelData.get( selectedRow );
                if ( key!=null )
                    setModel( doc.get( key.toString() ) );
            }
        }
    }
}

class ModelTable extends DefaultTableModel {
    private Vector keys;

    public ModelTable( Vector keys ) {
        this.keys = keys;
    }

    public int indexOf( Object key ) {
        return keys==null?-1:keys.indexOf( key );
    }

    public Object get( int index ) {
        try {
            return keys.get( index );
        } catch ( Exception e ) {
            return null;
        }
    }

    public int getColumnCount() {
        return 1;
    }

    public String getColumnName( int col ) {
        return LocalizedStrings.get( "Object" );
    }

    public int getRowCount() {
        return keys==null?0:keys.size();
    }

    public Object getValueAt( int row, int col ) {
        return get( row );
    }

    public boolean isCellEditable( int row, int col ) {
        return false;
    }
}

class ModelAttributesTable
    extends AbstractTableModel
    implements ModelAccessEventListener {

    private Model m;
    private Hashtable knownAttribs;
    private Object[] attribs = new Object[0];

    public ModelAttributesTable( Model m ) {
        this.m = m;
        if ( m!=null ) {
            rebuild();
            m.addAccessListener( this );
        }
    }

    protected void finalize() throws Throwable {
	super.finalize();
        if ( m!=null )
            m.removeAccessListener( this );
    }

    protected void rebuild() {
        Iterator i = m.iterator();

        SortedSet sortedKeys = new TreeSet();
        while ( i.hasNext() ) {
            String key = i.next().toString();
            if ( key.startsWith( WidgetModel.TEMP_PREFIX )
                 || key.startsWith( WidgetModel.INTERNAL_PREFIX ) )
                continue;
            sortedKeys.add( key );
        }

        attribs = sortedKeys.toArray();
        knownAttribs = new Hashtable();
        for ( int j=0; j<attribs.length; j++ ) {
            String key = (String)attribs[j];
            knownAttribs.put( key, new Integer( j ) );
        }

        fireTableStructureChanged();
    }

    public void modelAccessEvent( ModelAccessEvent e ) {
        switch ( e.getID() ) {
            case AccessEvent.PUT_EVENT:
                Integer i = (Integer)knownAttribs.get( e.getKey().toString() );
                if ( i!=null )
                    fireTableRowsUpdated( i.intValue(), i.intValue() );
                    break;
            case AccessEvent.CREATE_EVENT:
            case AccessEvent.REMOVE_EVENT:
                rebuild();
                break;
        }
    }

    public int getColumnCount() {
        return 3;
    }

    public int getRowCount() {
        return attribs.length;
    }

    public Object getValueAt( int row, int col ) {
        if ( attribs.length>0 ) {
            switch( col ) {
                case 0: return attribs[row];
                case 1: return m.getGroupName( attribs[row] );
                //case 2: return new Boolean( m.hasChanged( attribs[row] ) );
                default: return m.get( attribs[row] );
            }
        } else
            return null;
    }

    public String getColumnName( int col ) {
        switch( col ) {
            case 0: return LocalizedStrings.get( "Attribute" );
            case 1: return LocalizedStrings.get( "Group" );
            //case 2: return LocalizedStrings.get( "Changed" );
            default: return LocalizedStrings.get( "Value" );
        }
    }

    public boolean isCellEditable( int row, int col ) {
        return false;
    }
}
