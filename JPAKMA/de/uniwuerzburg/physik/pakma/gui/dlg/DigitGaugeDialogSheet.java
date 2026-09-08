package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.gauges.*;


public class DigitGaugeDialogSheet extends PropertyDialogSheetIA
{
    // Alle Labels definieren
    private JLabel lVorKomma = new JLabel( LT( "pre decimal places" ) );
    private JLabel lNachKomma = new JLabel( LT( "post decimal places" ) );
    private JLabel lValue = new JLabel( LT( "Measurement" ) );

    // Die Textfelder definieren
    private JTextField tVorKomma = new JTextField(10);
    private JTextField tNachKomma = new JTextField(10);
    private JTextField tValue = new JTextField(10);

    public DigitGaugeDialogSheet( PropertyDialog owner, String title ) {
        super( owner, title );

        // Dialog zusammensetzen
        setLayout(new TableLayout("lf", 10));
        add( lVorKomma );
        add( tVorKomma );
        add( lNachKomma );
        add( tNachKomma );
        add( lValue );
        add( tValue );
    }

    public JComponent getStandardInputTarget() {
        return tValue;
    }
	  
    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        int dotpos = wm.getInt( DigitGaugeWidget.ATTR_DOTPOS );
        int digits = wm.getInt( DigitGaugeWidget.ATTR_DIGIT );
        tVorKomma.setText( String.valueOf( dotpos ) );
        tNachKomma.setText( String.valueOf( digits - dotpos ) );
        tValue.setText( wm.getString( AbstractGauge.ATTR_TERM_VALUE ) );
        if ( tValue.getText().equals( "" ) )
            tValue.setText( String.valueOf( wm.getString( AbstractGauge.ATTR_VALUE ) ) );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        int vorkomma;
        int nachkomma;
        try {
            vorkomma = Integer.parseInt( tVorKomma.getText() );
        } catch( NumberFormatException e ) {
            vorkomma = 1;
        }
        try {
            nachkomma = Integer.parseInt( tNachKomma.getText() );
        } catch( NumberFormatException e ) {
            nachkomma = 1;
        }
        wm.beginTransaction();
        wm.setInt( DigitGaugeWidget.ATTR_DOTPOS, vorkomma );
        wm.setInt( DigitGaugeWidget.ATTR_DIGIT, vorkomma + nachkomma );
        double value;
        try {
            value = Double.parseDouble( tValue.getText() );
            wm.remove( AbstractGauge.ATTR_TERM_VALUE );
            wm.setDouble( AbstractGauge.ATTR_VALUE, value );
        } catch( NumberFormatException e ) {
            wm.setString( AbstractGauge.ATTR_TERM_VALUE, tValue.getText() );
            wm.setDouble( AbstractGauge.ATTR_VALUE, 0.0 );
        }
        wm.endTransaction();
    }
}
