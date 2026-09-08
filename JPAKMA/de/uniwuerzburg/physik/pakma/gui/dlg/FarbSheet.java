package de.uniwuerzburg.physik.pakma.gui.dlg;
import java.awt.Color;

import javax.swing.JColorChooser;
import javax.swing.JPanel;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;

public class FarbSheet extends PropertyDialogSheet
{
    public final static String ATTR_TERM_COLOR_R = new String( "colortermr" );
    public final static String ATTR_TERM_COLOR_G = new String( "colortermg" );
    public final static String ATTR_TERM_COLOR_B = new String( "colortermb" );
    public final static String ATTR_TERM_COLOR_ALPHA = new String( "colortermalpha" );

    // Eingangsfarbe des Widgets
    Color color = null;  //new model.getColor( WidgetModel.ATTR_COLOR ); 

    // Colorchooser wird in loadProperties() mit der "richtigen" Widgetfarbe initialisiert
    JColorChooser cs = new JColorChooser();

    public FarbSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new TableLayout( "f", 10 ) );
        JPanel pFarbe = createSubPanel( LT( "Color" ) );
        pFarbe.setLayout( new TableLayout( "c", 10 ) );
        pFarbe.add( cs );
        add( pFarbe );
    }

    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        color = wm.getColor( WidgetModel.ATTR_COLOR );
        cs.setColor( color );
    }

    public void setWidgetColor( WidgetModel model, Color c ) {
        model.beginTransaction();
        model.setColor( WidgetModel.ATTR_COLOR,
                        new Color( c.getRed(), c.getGreen(), c.getBlue(), color.getAlpha() ) );
        model.endTransaction();
    }

    public void saveProperties(Model model) {
        WidgetModel wm = (WidgetModel)model;
        wm.beginTransaction();
        wm.setColor( WidgetModel.ATTR_COLOR, cs.getColor() );
        wm.endTransaction();
    }
}


