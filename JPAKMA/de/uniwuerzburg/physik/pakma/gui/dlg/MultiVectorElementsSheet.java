//
//  MultiVectorElementsSheet.java
//  jpakma
//
//  Created by Stefan Schoenberger on Tue May 20 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Insets;
import java.awt.Component;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.Iterator;

import javax.swing.BorderFactory;
import javax.swing.DefaultCellEditor;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JColorChooser;
import javax.swing.JComponent;
import javax.swing.JDialog;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.SwingConstants;
import javax.swing.border.Border;
import javax.swing.table.AbstractTableModel;
import javax.swing.table.TableCellRenderer;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

/**
 *
 * Eigenschaftsdialog-Seite mit den den Parametern der Einzelvektoren
 * der MultiVectorWidgets.
 *
 **/

public class MultiVectorElementsSheet extends MultiVectorSheetBase {
    private WidgetModel wm = null;
    protected MultiVectorTableModel tableModel = null;
    protected JTable table = new JTable( new MultiVectorTableModel() );

    public MultiVectorElementsSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );

        setUpColorRenderer( table );
        setUpColorEditor( table );
        JScrollPane scrollpane = new JScrollPane( table );
        add( scrollpane );

        JPanel p = new JPanel( new BorderLayout() );
        JButton btnClear = new JButton( LocalizedStrings.get( "Reset all values to default" ) );
        btnClear.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                if ( tableModel==null || wm==null )
                    return;
                clearUnusedAttributes( wm, 0, MultiVectorWidget.PREFIX_LENGTH );
                clearUnusedAttributes( wm, 0, MultiVectorWidget.PREFIX_ANGLE );
                clearUnusedAttributes( wm, 0, MultiVectorWidget.PREFIX_COLOR );
                tableModel.fireTableStructureChanged();
            }
        } );
        p.add( btnClear, BorderLayout.CENTER );
        add( p );
    }

    private void setUpColorRenderer(JTable table) {
        table.setDefaultRenderer( Color.class,
                                  new ColorRenderer( true ) );
    }

    private void setUpColorEditor( JTable table ) {
        final JButton button = new JButton( "" ) {
            public void setText( String s ) {
            }
        };
        button.setBackground( Color.white );
        button.setBorderPainted( false );
        button.setMargin( new Insets( 0, 0, 0, 0 ) );

        final ColorEditor colorEditor = new ColorEditor( button );
        table.setDefaultEditor( Color.class, colorEditor );

        final JColorChooser colorChooser = new JColorChooser();
        ActionListener okListener = new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                colorEditor.currentColor = colorChooser.getColor();
            }
        };
        final JDialog dialog = JColorChooser.createDialog( button,
                                                           "Pick a Color",
                                                           true,
                                                           colorChooser,
                                                           okListener,
                                                           null );

        button.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                button.setBackground( colorEditor.currentColor );
                colorChooser.setColor( colorEditor.currentColor );
                dialog.setLocationRelativeTo( button );
                dialog.show();
            }
        } );
    }    
    
    public JComponent getStandardInputTarget() {
        return table;
    }

    public void loadProperties( Model model ) {
        wm = (WidgetModel)model;

        table.setModel( tableModel = new MultiVectorTableModel( wm ) );
    }

    public void saveProperties( Model model ) {
        wm = (WidgetModel)model;
        int count = wm.getInt( MultiVectorWidget.ATTR_COUNT );
        clearUnusedAttributes( wm, count, MultiVectorWidget.PREFIX_LENGTH );
        clearUnusedAttributes( wm, count, MultiVectorWidget.PREFIX_ANGLE );
        clearUnusedAttributes( wm, count, MultiVectorWidget.PREFIX_COLOR );
        wm = null;
    }

    //  zum L�schen der �berz�hlichen Attribute "colorX", "angleX" und "lengthX"
    protected void clearUnusedAttributes( WidgetModel wm, int index, String prefix ) {
        int prefixlen = prefix.length();
        Iterator i = wm.getIterator();
        while ( i.hasNext() ) {
            String key = i.next().toString();
            if ( key.length()>prefixlen && key.startsWith( prefix ) ) {
                try {
                    int n = getNum( key, prefixlen );
                    if ( n>=index ) {
                        wm.remove( key );
                    }
                } catch ( Exception e ) {
                }
            }
        }
    }

    private int getNum( String s, int pos ) {
        int n = 0;
        int count = 0;

        while ( pos<s.length() ) {
            int ch = s.charAt( pos++ );
            if ( ch>='0' && ch<='9' ) {
                n = n*10 + (ch-'0');
                ++count;
            } else
                break;
        }
        return count>0?n:-1;
    }
}

class ColorEditor extends DefaultCellEditor {
    Color currentColor = null;

    public ColorEditor( JButton b ) {
        super( new JCheckBox() );
        editorComponent = b;
        setClickCountToStart( 1 );
        b.addActionListener( new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                fireEditingStopped();
            }
        });
    }

    protected void fireEditingStopped() {
        super.fireEditingStopped();
    }

    public Object getCellEditorValue() {
        return currentColor;
    }

    public Component getTableCellEditorComponent( JTable table,
                                                  Object value,
                                                  boolean isSelected,
                                                  int row,
                                                  int column ) {
        ((JButton)editorComponent).setText( value.toString() );
        currentColor = (Color)value;
        return editorComponent;
    }
}

class ColorRenderer extends JLabel implements TableCellRenderer {
    Border unselectedBorder = null;
    Border selectedBorder = null;
    boolean isBordered = true;

    public ColorRenderer( boolean isBordered ) {
        super();
        this.isBordered = isBordered;
        setOpaque( true );
    }

    public Component getTableCellRendererComponent( JTable table,
                                                    Object color,
                                                    boolean isSelected,
                                                    boolean hasFocus,
                                                    int row,
                                                    int column ) {
        Color c = (Color)color;
        setBackground( c );
        int r = c.getRed();
        int g = c.getGreen();
        int b = c.getBlue();
        int i = (r+g+b)/3;
        setHorizontalAlignment( SwingConstants.CENTER );
        setForeground( i>128?Color.black:Color.white );
        setText( r+"/"+g+"/"+b );
        if ( isBordered ) {
            if ( isSelected ) {
                if ( selectedBorder == null ) {
                    selectedBorder = BorderFactory.createMatteBorder( 2, 5, 2, 5,
                                                                      table.getSelectionBackground());
                }
                setBorder( selectedBorder );
            } else {
                if ( unselectedBorder == null ) {
                    unselectedBorder = BorderFactory.createMatteBorder( 2, 5, 2, 5,
                                                                        table.getBackground());
                }
                setBorder( unselectedBorder );
            }
        }
        return this;
    }
}


class MultiVectorTableModel extends AbstractTableModel implements ModelAccessEventListener {
    private final static String EMPTY_ENTRY = "*";
    private WidgetModel model;

    public MultiVectorTableModel() {
        this( null );
    }
    
    public MultiVectorTableModel( WidgetModel wm ) {
        this.model = wm;
        if ( model!=null )
            model.addAccessListener( this );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        if ( model!=null ) {
            model.removeAccessListener( this );
            model.beginTransaction();
            try {
                int count = getRowCount();
                for ( int i=0; i<count; i++ )
                    model.remove( "~polar"+i );
            } finally {
                model.endTransaction();
            }
        }
    }

    public void modelAccessEvent( ModelAccessEvent e ) {
        if ( e.getID()==ModelAccessEvent.GET_EVENT )
            return;
        String key = e.getKey().toString();
        if ( key.equals( WidgetModel.TEMP_PREFIX+MultiVectorWidgetBase.ATTR_COUNT ) )
            fireTableStructureChanged();
    }
    
    public int getColumnCount() {
        return 6;
    }

    public int getRowCount() {
        if ( model==null )
            return 0;
        else {
            int c = 0;
            if ( model.contains( WidgetModel.TEMP_PREFIX+MultiVectorWidgetBase.ATTR_COUNT ) )
                c = model.getInt( WidgetModel.TEMP_PREFIX+MultiVectorWidgetBase.ATTR_COUNT );
            else
                c = model.getInt( MultiVectorWidgetBase.ATTR_COUNT );
            return c<0?0:c>128?128:c;
        }
    }

    protected String loadDouble( String attr, int row ) {
        String prop = attr+row;
        String s = PropertyDialogSheet.loadDouble( model, prop, null );
        if ( s==null ) {
            if ( model.contains( prop ) )
                s = String.valueOf( model.getDouble( prop ) );
            else
                s = EMPTY_ENTRY;
        }
        return s;
    }

    protected boolean isPolar( int row ) {
        boolean polar = false;
        if ( model.contains( "~polar"+row ) )
            polar = model.getBoolean( "~polar"+row );
        else
            polar = !model.contains( MultiVectorWidget.ATTR_POS_X+row )
                && !model.contains( MultiVectorWidget.ATTR_POS_Y+row );
        return polar;
    }

    protected boolean isGlobalRelative() {
        boolean rel = model.getBoolean( MultiVectorWidget.ATTR_REL_ANGLES );
        return model.getBoolean( MultiVectorWidget.ATTR_RELATIVE, rel );
    }

    protected void moveAttr( int row, String attrFrom, String attrTo ) {
        attrFrom = attrFrom+row;
        attrTo = attrTo+row;
        Object o = model.get( attrFrom, null );
        if ( o!=null ) {
            model.put( attrTo, o );
            model.remove( attrFrom );
        } else
            model.remove( attrTo );
        attrFrom = attrFrom+PropertyDialogSheet.SCRIPT_SUFFIX;
        attrTo = attrTo+PropertyDialogSheet.SCRIPT_SUFFIX;
        o = model.get( attrFrom );
        if ( o!=null ) {
            model.put( attrTo, o );
            model.remove( attrFrom );
        } else
            model.remove( attrTo );
    }        
    
    public Object getValueAt( int row, int col ) {
        switch ( col ) {
            case 0:
                return String.valueOf( row+1 );
            case 1:
                return new Boolean( isPolar( row ) );
            case 2:
                return new Boolean( model.getBoolean( MultiVectorWidget.PREFIX_RELATIVE+row,
                                                      model.getBoolean( MultiVectorWidget.ATTR_RELATIVE ) ) );
            case 3:
                if ( isPolar( row ) )
                    return loadDouble( MultiVectorWidget.PREFIX_LENGTH, row );
                else
                    return loadDouble( MultiVectorWidget.ATTR_POS_X, row );
            case 4:
                if ( isPolar( row ) )
                    return loadDouble( MultiVectorWidget.PREFIX_ANGLE, row );
                else
                    return loadDouble( MultiVectorWidget.ATTR_POS_Y, row );
            case 5:
                return model.getColor( MultiVectorWidget.PREFIX_COLOR+row,
                                       model.getColor( WidgetModel.ATTR_COLOR ) );
        }
        return "";
    }

    public void setValueAt( Object value, int row, int col ) {
        String val = value.toString().trim();
        String key = null;
        switch( col ) {
            case 1:
                model.setBoolean( "~polar"+row, ((Boolean)value).booleanValue() );
                model.beginTransaction();
                try {
                    if ( ((Boolean)value).booleanValue() ) {
                        // sollen Polarkoordinaten sein
                        moveAttr( row, MultiVectorWidget.ATTR_POS_X,
                                  MultiVectorWidget.PREFIX_LENGTH );
                        moveAttr( row, MultiVectorWidget.ATTR_POS_Y,
                                  MultiVectorWidget.PREFIX_ANGLE );
                    } else {
                        moveAttr( row, MultiVectorWidget.PREFIX_LENGTH,
                                  MultiVectorWidget.ATTR_POS_X );
                        moveAttr( row, MultiVectorWidget.PREFIX_ANGLE,
                                  MultiVectorWidget.ATTR_POS_Y );
                    }
                } finally {
                    model.endTransaction();
                }
                break;
            case 2:
                boolean rel = ((Boolean)value).booleanValue();
                if ( rel != isGlobalRelative() );
                    model.setBoolean( MultiVectorWidget.PREFIX_RELATIVE+row,
                                      ((Boolean)value).booleanValue() );
                break;
            case 3:
                if ( isPolar( row ) )
                    key = MultiVectorWidget.PREFIX_LENGTH+row;
                else
                    key = MultiVectorWidget.ATTR_POS_X+row;
                break;
            case 4:
                if ( isPolar( row ) )
                    key = MultiVectorWidget.PREFIX_ANGLE+row;
                else
                    key = MultiVectorWidget.ATTR_POS_Y+row;
                break;
            case 5:
                model.setColor( MultiVectorWidget.PREFIX_COLOR+row, (Color)value );
                break;
        }
        if ( key!=null ) {
            if ( val.length()>0 && !val.equals( EMPTY_ENTRY ) )
                PropertyDialogSheet.saveDouble( model, key, val );
            else {
                model.remove( key );
                model.remove( key+PropertyDialogSheet.SCRIPT_SUFFIX );
            }
        }
    }

    public String getColumnName( int col ) {
        switch( col ) {
            case 0:
                return LocalizedStrings.get( "Vector" );
            case 1:
                return LocalizedStrings.get( "Polar" );
            case 2:
                return LocalizedStrings.get( "Relative" );
            case 3:
                return LocalizedStrings.get( "Length/x" );
            case 4:
                return LocalizedStrings.get( "Angle/y" );
            case 5:
                return LocalizedStrings.get( "Color" );
        }
        return "";
    }

    public Class getColumnClass( int col ) {
        switch ( col ) {
            case 0: return String.class;
            case 1: return Boolean.class;
            case 2: return Boolean.class;
            case 3: return String.class;
            case 4: return String.class;
            case 5: return Color.class;
            default: return String.class;
        }
    }

    public boolean isCellEditable( int row, int col ) {
        return col>0 && col<6;
    }
}
