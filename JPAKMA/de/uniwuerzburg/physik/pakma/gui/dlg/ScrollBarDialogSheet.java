package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class ScrollBarDialogSheet extends PropertyDialogSheet
{
    // Alle Labels definieren
    private JLabel lMin;
    private JLabel lMax;
    private JLabel lInc;

    // Die Textfelder definieren
    private JTextField tMin = new JTextField( 6 );
    private JTextField tMax = new JTextField( 6 );
    private JTextField tInc = new JTextField( 6 );

    private JCheckBox cbMin;
    private JTextField tMinPre = new JTextField( 10 );
    private JTextField tMinPost = new JTextField( 10 );
    private JCheckBox cbMax;
    private JTextField tMaxPre = new JTextField( 10 );
    private JTextField tMaxPost = new JTextField( 10 );
    private JCheckBox cbValue;
    private JTextField tValuePre = new JTextField( 10 );
    private JTextField tValuePost = new JTextField( 10 );

    private TextFormatPane pRangeFormat;

    public ScrollBarDialogSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout("f") );
 
        JPanel pRange = new JPanel();

        lMin = new JLabel( LT( "Minimum:" ) );
        lMax = new JLabel( LT( "Maximum:" ) );
        lInc = new JLabel( LT( "Increment:" ) );

        pRange.setLayout( new TableLayout( "ff" ) );
        JPanel pRange1 = createSubPanel( LT( "Range" ) );
        pRange1.setLayout( new TableLayout( "lf" ) );
        pRange1.add( lMin );
        pRange1.add( tMin );
        pRange1.add( lMax );
        pRange1.add( tMax );
        pRange1.add( lInc );
        pRange1.add( tInc );
        pRange.add( pRange1 );
        
        pRangeFormat = new TextFormatPane( ScrollbarWidget.ATTR_RANGE_FORMAT,
                                           LT( "Number format" ) );
        pRange.add( pRangeFormat );
        add( pRange );

        cbMin = new JCheckBox( LT( "Minimum" ) );
        cbMax = new JCheckBox( LT( "Maximum" ) );
        cbValue = new JCheckBox( LT( "Value" ) );

        JPanel pLabels = createSubPanel( LT( "Labels" ) );
        pLabels.setLayout( new TableLayout( "lrfrf", 10 ) );
				
        // Erste Zeile
        pLabels.add( cbMin );
        pLabels.add( new JLabel( LT( "Pre:" ) ) );
        pLabels.add( tMinPre );
        pLabels.add( new JLabel( LT( "Post:" ) ) );
        pLabels.add( tMinPost );

        // Zweite Zeile
        pLabels.add( cbMax );
        pLabels.add( new JLabel( LT( "Pre:" ) ) );
        pLabels.add( tMaxPre );
        pLabels.add( new JLabel( LT( "Post:" ) ) );
        pLabels.add( tMaxPost );

        // Dritte Zeile
        pLabels.add( cbValue );
        pLabels.add( new JLabel( LT( "Pre:" ) ) );
        pLabels.add( tValuePre );
        pLabels.add( new JLabel( LT( "Post:" ) ) );
        pLabels.add( tValuePost );

        add( pLabels );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        String s;
        double d;
        boolean b;

        d = wm.getDouble( ScrollbarWidget.ATTR_MIN );
        tMin.setText( String.valueOf( d ) );
        d = wm.getDouble( ScrollbarWidget.ATTR_MAX );
        tMax.setText( String.valueOf( d ) );
        d = wm.getDouble( ScrollbarWidget.ATTR_INC );
        tInc.setText( String.valueOf( d ) );

        b = wm.getBoolean( ScrollbarWidget.ATTR_MIN_LABEL );
        cbMin.setSelected( b );
        b = wm.getBoolean( ScrollbarWidget.ATTR_MAX_LABEL );
        cbMax.setSelected( b );
        b = wm.getBoolean( ScrollbarWidget.ATTR_VALUE_LABEL );
        cbValue.setSelected( b );

        s = wm.getString( ScrollbarWidget.ATTR_MIN_LABEL_PRE );
        tMinPre.setText( s );
        s = wm.getString( ScrollbarWidget.ATTR_MIN_LABEL_POST );
        tMinPost.setText( s );
        s = wm.getString( ScrollbarWidget.ATTR_MAX_LABEL_PRE );
        tMaxPre.setText( s );
        s = wm.getString( ScrollbarWidget.ATTR_MAX_LABEL_POST );
        tMaxPost.setText( s );
        s = wm.getString( ScrollbarWidget.ATTR_VALUE_LABEL_PRE );
        tValuePre.setText( s );
        s = wm.getString( ScrollbarWidget.ATTR_VALUE_LABEL_POST );
        tValuePost.setText( s );
        pRangeFormat.loadProperties( model );
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        double min, max, i;
        int steps;

        wm.beginTransaction();
        try {
            try {
                min = Double.parseDouble( tMin.getText() );
            } catch( NumberFormatException e ) {
                min = 0.0;
            }
            try {
                max = Double.parseDouble( tMax.getText() );
            } catch( NumberFormatException e ) {
                max = 100.0;
            }
            try {
                i = Double.parseDouble( tInc.getText() );
            } catch( NumberFormatException e ) {
                i = 1.0;
            }
            if ( min==max ) {
                max = min + 10.0;
            } else if ( min>max ) {
                double tmp = min;
                min = max;
                max = tmp;
            }
            if ( i<0.0 )
                i = -i;
            if ( i==0.0 || i>max-min )
                i = (max-min)/10.0;

            wm.setDouble( ScrollbarWidget.ATTR_MIN, min );
            wm.setDouble( ScrollbarWidget.ATTR_MAX, max );
            wm.setDouble( ScrollbarWidget.ATTR_INC, i );
            wm.setDouble( ScrollbarWidget.ATTR_VALUE, 0.0 );
            wm.setInt( ScrollbarWidget.ATTR_INTVALUE, 0 );

            wm.setBoolean( ScrollbarWidget.ATTR_MIN_LABEL,
                           cbMin.isSelected() );
            wm.setBoolean( ScrollbarWidget.ATTR_MAX_LABEL,
                           cbMax.isSelected() );
            wm.setBoolean( ScrollbarWidget.ATTR_VALUE_LABEL,
                           cbValue.isSelected() );

            wm.setString( ScrollbarWidget.ATTR_MIN_LABEL_PRE,
                          tMinPre.getText() );
            wm.setString( ScrollbarWidget.ATTR_MIN_LABEL_POST,
                          tMinPost.getText() );
            wm.setString( ScrollbarWidget.ATTR_MAX_LABEL_PRE,
                          tMaxPre.getText() );
            wm.setString( ScrollbarWidget.ATTR_MAX_LABEL_POST,
                          tMaxPost.getText() );
            wm.setString( ScrollbarWidget.ATTR_VALUE_LABEL_PRE,
                          tValuePre.getText() );
            wm.setString( ScrollbarWidget.ATTR_VALUE_LABEL_POST,
                          tValuePost.getText() );

            pRangeFormat.saveProperties( model );
        } finally {
            wm.endTransaction();
        }
    }
}
