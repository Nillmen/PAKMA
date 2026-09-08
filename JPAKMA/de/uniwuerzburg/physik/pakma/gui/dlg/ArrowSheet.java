package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


public class ArrowSheet extends FusspunktSheet
{
    protected JLabel lBreite = new JLabel( LT( "Width" ) );
    protected JTextField tBreite = new JTextField( 15 );

    public ArrowSheet( PropertyDialog owner, String title ) {
        super( owner, title );

        JPanel pExt = createSubPanel( LT( "More properties:" ) );
        pExt.setLayout( new TableLayout( "lf", 10 ) );
        pExt.add( lBreite );
        pExt.add( tBreite );
        add( pExt );
    }

    public void loadProperties( Model model ) {
        super.loadProperties( model );
        WidgetModel wm = (WidgetModel)model;
        tBreite.setText( String.valueOf( wm.getDouble( ArrowWidget.ATTR_BREADTH,
                                                       VectorWidget.DEF_BREADTH ) ) );
    }

    public void saveProperties( Model model ) {
        super.saveProperties( model );
        WidgetModel wm = (WidgetModel)model;

        wm.beginTransaction();
        try {
            double d = Double.parseDouble( tBreite.getText() );
            wm.setDouble( ArrowWidget.ATTR_BREADTH, d );
            wm.setInt( WidgetModel.ATTR_WIDTH, (int)d );
        } catch( NumberFormatException e ) {
        }
        wm.endTransaction();
    }
}
