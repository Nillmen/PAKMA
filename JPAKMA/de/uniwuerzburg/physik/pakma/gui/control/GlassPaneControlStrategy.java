package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.Component;
import java.awt.Point;

import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * Diese Control-Klasse unterscheidet sich von den anderen dadurch,
 * da� sie die Kontrolle �ber den gesamten Zeichenbereich (inklusive
 * Men�- und Toolbar-Bereich!) besitzt, da sie mit dem glass pane
 * verbunden wird.
 *
 * @version $Revision: 1.3 $
 **/

public abstract class GlassPaneControlStrategy extends ControlStrategy {
    private Widget source;

    public GlassPaneControlStrategy( Widget source ) {
        this.source = source;
    }

    public Widget getSource() {
        return source;
    }

    public Component getGlassPane() {
        return getSource().getRootPane().getGlassPane();
    }

    public void grabGlassPane() {
        Component gp = getGlassPane();
        gp.addMouseListener( this );
        gp.addMouseMotionListener( this );
        gp.setVisible( true );
    }

    protected void releaseGlassPane() {
        Component gp = getGlassPane();
        gp.setVisible( false );
        gp.removeMouseListener( this );
        gp.removeMouseMotionListener( this );
    }

    /**
     * Umrechnen einer Position relativ zum glass pane in eine
     * Position relativ zum WidgetPanel, auf dem das Source-Widget
     * liegt
     */
    protected Point panelPosition( Point p ) {
        WidgetPanel wp = getSource().getPanel();
        Component gp = getGlassPane();
        Point gpPos = gp.getLocationOnScreen();
        Point wpPos = wp.getLocationOnScreen();
        return new Point( (int)(p.getX()-wpPos.getX()+gpPos.getX()),
                          (int)(p.getY()-wpPos.getY()+gpPos.getY()) );
    }
}
