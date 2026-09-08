package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Point;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * Diese Klasse dient als Vorlage f�r alle Anzeigen
 **/
public abstract class AbstractGauge extends Widget {
    final static public String ATTR_VALUE = "value";
    final static public String GROUP_VALUE = "value";
    public final static String ATTR_TERM_VALUE = "valueterm";

    private double value = 0.0;

    /**
     * Konstruktor f�r ein AbstractAnzeige-Objekt
     **/
    public AbstractGauge( WidgetModel model ) {
        super( model );
    }

    /**
     * Diese Methode wird aufgerufen, wenn neue Daten bereitstehen und ein
     * Aktualisierung der Anzeige n�tig ist
     * @param o Datenquelle-Objekt, das die darzustellenden Daten liefert
     * @param arg wird nicht verwendet
     **/
    public void update( Observable o ) {
        super.update( o );
        value = model.getDouble( ATTR_VALUE );
    }

    public void initializeModel( WidgetModel wm,
                                 Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setDouble( ATTR_VALUE, 0.0 );
        wm.assignGroup( ATTR_VALUE, GROUP_VALUE );
    }

//    public ContextMenu getContextMenu() {
//        ContextMenu m = super.getContextMenu();
//        m.add( LT( "Change properties..." ),
//               createPropertyDlgEntry( getModel() ) );
//        return m;
//    }

    /**
     * Die Standardfarbe wird haupts�chlich f�r die Zeiger verwendet
     **/
    public Color getPreferredColor() {
        return Color.red;
    }

    /**
     * Diese Methode holt den aktuellen Me�wert von der Datenquelle
     * @return der aktuelle Me�wert
     **/
    public double getValue() {
        return value;
    }

    // Zentriert einen String
    protected void centerString( Graphics g, String str, int y ) {
        int xt = (int)((getWidth()-(g.getFontMetrics().stringWidth( str )))/2);
        g.drawString( str, xt, y );
    }

    protected String getFunctionScript( WidgetModel wm )  {
        if ( wm == null )
            return null;
        String term = wm.getString( ATTR_TERM_VALUE );
        if ( ( term!=null ) && ( !term.equals("") ) ) {
            String script = new String();
            script += "<" + wm.getName() + ">.";
            script += "setValue";
            script += "(" + term + ");";
            return script;
        } else
            return null;
    }

    protected void paintBackground( Graphics g ) {
    }

    protected void paintBorder( Graphics g ) {
    }
}
