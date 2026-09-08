package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.event.FocusAdapter;
import java.awt.event.FocusEvent;

import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


public class CoordinateWidgetSheet extends PropertyDialogSheet
{
    // Alle Labels definieren
    private JLabel lXRange = new JLabel( "x " + LT( "range" ) );
    private JLabel lYRange = new JLabel( "y " + LT( "range" ) );
    private JLabel lXAxis = new JLabel( "x " + LT( "axis" ) );
    private JLabel lYAxis = new JLabel( "y " + LT( "axis" ) );  

    // Die Textfelder definieren
    private JTextField tXRange = new JTextField( 12 );
    private JTextField tYRange = new JTextField( 12 );
  
    //Comboboxen
    String[] sXAxis = { LT( "To the left" ), LT( "To the right" ) };
    String[] sYAxis = { LT( "Upward" ), LT( "Downward" ) };
    private JComboBox cbXAxis = new JComboBox( sXAxis );
    private JComboBox cbYAxis = new JComboBox( sYAxis );

    public CoordinateWidgetSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        final WidgetModel wm = (WidgetModel)(owner.getModel());

        setLayout( new TableLayout( "f", 10 ) );
    
        // FocusListener fuer Textfelder hinzufuegen
        tXRange.addFocusListener( new FocusAdapter() {
            public void focusGained( FocusEvent e ) {
                setXActive( wm, true );
                setYActive( wm, false );
            }
            public void focusLost( FocusEvent e ) {
                resetActive(wm);
            }
        });

        tYRange.addFocusListener( new FocusAdapter() {
            public void focusGained(FocusEvent e){
                setXActive( wm, false );
                setYActive( wm, true );
            }
            public void focusLost( FocusEvent e ) {
                resetActive(wm);
            }
        });
    
        JPanel p = createSubPanel( LT( "Axes" ) );
        p.setLayout( new TableLayout( "lf", 10 ) );

        p.add( lXRange );
        p.add( tXRange );
        p.add( lYRange );
        p.add( tYRange );
        p.add( lXAxis );
        p.add( cbXAxis );
        p.add( lYAxis );
        p.add( cbYAxis );

        add( p );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
		
        tXRange.setText( String.valueOf( wm.getDouble( CoordinateWidget.ATTR_XRANGE ) ) );
        tYRange.setText( String.valueOf( wm.getDouble( CoordinateWidget.ATTR_YRANGE ) ) );
        cbXAxis.setSelectedIndex( wm.getInt( CoordinateWidget.ATTR_XDIRECTION ) );
        cbYAxis.setSelectedIndex( wm.getInt( CoordinateWidget.ATTR_YDIRECTION ) );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        Widget widget = WidgetFactory.getPrototype( wm );

        double xrange;
        double yrange;
        wm.beginTransaction();
        try {
            xrange = Double.parseDouble( tXRange.getText() );
        } catch( NumberFormatException e ) {
            xrange = 1.0;
        }
        try {
            yrange = Double.parseDouble( tYRange.getText() );
        } catch( NumberFormatException e ) {
            yrange = 1.0;
        }
        if ( xrange==0 )
            xrange = 1.0;
        if ( yrange==0 )
            yrange = 1.0;
        if ( xrange<0 )
            xrange = - xrange;
        if ( yrange<0 )
            yrange = - yrange;
        wm.setDouble( CoordinateWidget.ATTR_XRANGE, xrange );
        wm.setDouble( CoordinateWidget.ATTR_YRANGE, yrange );
        wm.setInt( CoordinateWidget.ATTR_XDIRECTION, cbXAxis.getSelectedIndex() );
        wm.setInt( CoordinateWidget.ATTR_YDIRECTION, cbYAxis.getSelectedIndex() );
        wm.endTransaction();
        resetActive( wm );
    }
  
/*  
    public void refuseAllValues() {
  	super.refuseAllValues();
  	resetActive();
    }
*/
    private void setXActive( WidgetModel model, boolean b ) {
        model.setInt( CoordinateWidget.ATTR_XACTIVE, b?1:0 );
    }

    private void setYActive( WidgetModel model, boolean b ) {
        model.setInt( CoordinateWidget.ATTR_YACTIVE, b?1:0 );
    }

    private void resetActive(WidgetModel model) {
        model.setInt( CoordinateWidget.ATTR_XACTIVE, 0 );
        model.setInt( CoordinateWidget.ATTR_YACTIVE, 0 );
    }
}
