package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.geom.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
*
* Basis-Ortsdialog fuer ArrowWidget
*
*/

public class FusspunktSheet extends PropertyDialogSheetIA
{
    public final static String ATTR_TERM_X_START = new String( "xstartterm" );
    public final static String ATTR_TERM_Y_START = new String( "ystartterm" );

    // Alle Labels definieren
    protected JLabel lXStart = new JLabel( "X" );
    protected JLabel lYStart = new JLabel( "Y" );

    // Die Textfelder definieren
    // Die Textfelder bestimmen die Breite des Dialogs
    protected JTextField tXStart = new JTextField( 15 );
    protected JTextField tYStart = new JTextField( 15 );

    JPanel pExt = new JPanel();

    public FusspunktSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout ( new TableLayout( "f", 10 ) );

        JPanel pStart = createSubPanel( LT( "Vector tail" ) );
        pStart.setLayout( new TableLayout( "lf", 10 ) );
        pStart.add( lXStart );
        pStart.add( tXStart );
        pStart.add( lYStart );
        pStart.add( tYStart );

        add( pStart );
    }

    public JComponent getStandardInputTarget() {
        return tXStart;
    }

    public void loadProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;

        Point2D from = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT );
        CoordinateTransform ct = new CoordinateTransform( wm );
        from = ct.transformFromScreen( from );

        tXStart.setText( wm.getString( ATTR_TERM_X_START ) );
        tYStart.setText( wm.getString( ATTR_TERM_Y_START ) );
        if ( tXStart.getText().equals("") )
            tXStart.setText( String.valueOf( from.getX() ) );
        if ( tYStart.getText().equals("") )
            tYStart.setText( String.valueOf( from.getY() ) );
    }

    public void saveProperties(Model model){
        WidgetModel wm = (WidgetModel)model;

        Point2D to = wm.getPoint( ArrowWidget.NAME_OF_ENDPOINT );
        double xstart;
        double ystart;
        wm.beginTransaction();
        try {
            xstart = Double.parseDouble( tXStart.getText() );
            wm.remove( ATTR_TERM_X_START );
        } catch ( NumberFormatException e ) {
            xstart = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT ).getX();
            wm.setString( ATTR_TERM_X_START, tXStart.getText() );
        }
        try {
            ystart = Double.parseDouble( tYStart.getText() );
            wm.remove( ATTR_TERM_Y_START );
        } catch ( NumberFormatException e ) {
            ystart = wm.getPoint( ArrowWidget.NAME_OF_STARTPOINT ).getY();
            wm.setString( ATTR_TERM_Y_START, tYStart.getText() );
        }
        wm.endTransaction();

        Command cmd = new ArrowWidgetCommand( wm, new Point2D.Double( xstart, ystart ), to);
        cmd.execute( null );
    }
}
