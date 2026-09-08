package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;


/**
 *
 * @version $Revision: 1.14 $
 **/

public class RotateModifier extends WidgetModifier {
    public static final int SPOT_HAND = 1;
    public static final int SPOT_CENTER = 2;
    private static final int HAND_WIDTH = 12;
    private static final int HAND_HEIGHT = 12;
    private int hotspot;
    private double startAngle;
    private double angle;
    private int radius;
    private Point center;
    private Point hand;

    public RotateModifier( Widget widget ) {
        this( widget, 100, Color.black );
    }
    
    public RotateModifier( Widget widget, int radius ) {
        this( widget, radius, Color.black );
    }

    public RotateModifier( Widget widget, int radius, Color c ) {
        super( widget, c );
        /*
         * Der Modifier erh�lt die Gr��e des gesamten Panels, damit
         * der Drehpunkt �berall hin geschoben werden kann.  Dadurch
         * reagiert der Modifier (nicht das gedrehte Widget) etwas
         * tr�ge.
         */
        setBounds( widget.getPanel().getBounds() );
        hand = new Point();
        center = new Point();
        refitAll();
        refit();
    }

    protected void setSize( int radius ) {
        if ( radius < 70 ) radius = 70;
        this.radius = radius;
    }

    protected void refit() {
        if (hotspot == SPOT_CENTER) refitAll();
        hand.x = center.x + (int) ( 0.9 * radius * Math.sin( angle ) );
        hand.y = center.y + (int) ( 0.9 * radius * Math.cos( angle ) );
        repaint();
    }
    
    protected void refitAll() {
    	Point middle = new Point();
    	middle.x = widget.getX() + widget.getWidth() / 2 - getX();
        middle.y = widget.getY() + widget.getHeight() / 2 - getY();
        center.x = (int)( ( (TransformWidgetBase)widget ).getRotatePoint().getX() );
        center.y = (int)( ( (TransformWidgetBase)widget ).getRotatePoint().getY() );
        setSize( (int)Math.sqrt( (middle.x-center.x)*(middle.x-center.x)
                                 + (middle.y-center.y)*(middle.y-center.y) ) );   
        rotateTo( middle.x, middle.y );
    	startAngle = angle - model.getDouble( WidgetModel.ATTR_ANGLE );
    }

    public double getAngle() {
        double d = angle - startAngle;
        if ( d < 0 )
            d += 2 * Math.PI;
        return d;
    }

    public void setAngle( double angle ) {
        this.angle = angle;
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( isAntiAliased ) {
            ((Graphics2D) g).setRenderingHint( RenderingHints.KEY_ANTIALIASING,
                                               RenderingHints.VALUE_ANTIALIAS_ON );
        }
        g.setColor( color );
        g.drawLine( center.x, center.y, hand.x, hand.y );
        //Anfasser:
        if ( hotspot == SPOT_HAND )
            g.setColor( Color.red );
        g.fillOval( hand.x-HAND_WIDTH/2, hand.y-HAND_HEIGHT/2,
                    HAND_WIDTH, HAND_HEIGHT );
        g.setColor( Color.white );
        g.drawOval( hand.x-HAND_WIDTH/2, hand.y-HAND_HEIGHT/2,
                    HAND_WIDTH, HAND_HEIGHT );
        //Drehzentrum:
        g.drawOval( (int) center.getX()-HAND_WIDTH/2+1,
                    (int) center.getY()-HAND_HEIGHT/2+1,
                    HAND_WIDTH-2, HAND_HEIGHT-2 );
        if ( hotspot == SPOT_CENTER )
            g.setColor( Color.red );
        else
            g.setColor( color );
        g.drawOval( (int) center.getX()-HAND_WIDTH/2,
                    (int) center.getY()-HAND_HEIGHT/2,
                    HAND_WIDTH, HAND_HEIGHT );
        if ( hotspot == SPOT_CENTER )
            g.setColor( color );
    }

    public void rotateTo( int x, int y ) {
        double angle = Math.atan2( x - center.x, y - center.y );
        if ( angle < 0 )
            angle += 2 * Math.PI;
        setAngle( angle );
    }

    public int getHotSpot( int x, int y ) {
        //HotSpot des Anfassers:
        hotspot = SPOT_HAND;
        int hx = x;
        int hy = y;
        hx -= hand.x-HAND_WIDTH/2;
        hy -= hand.y-HAND_HEIGHT/2;
        if ( hx>=0 && hx<HAND_WIDTH && hy>=0 && hy<HAND_HEIGHT )
            return SPOT_HAND;
        //HotSpot des Drehzentrums:
        hotspot = SPOT_CENTER;
        hx = x;
        hy = y;
        hx -= center.x-HAND_WIDTH/2;
        hy -= center.y-HAND_HEIGHT/2;
        if ( hx>=0 && hx<HAND_WIDTH && hy>=0 && hy<HAND_HEIGHT )
            return SPOT_CENTER;
        hotspot = SPOT_NONE;
        return SPOT_NONE;
    }

    public ControlStrategy getControl() {
        return super.getControl();
    }

    protected void setup() {
        refit();
    }

    protected void update( Observable o ) {
    	//---Das hier wird v.a. nach UnDo ben�tigt:
    	center.x = (int)( ( (TransformWidgetBase)widget ).getRotatePoint().getX() );
        center.y = (int)( ( (TransformWidgetBase)widget ).getRotatePoint().getY() );
        startAngle = angle - model.getDouble( WidgetModel.ATTR_ANGLE );
        //---
        refit();
    }
}
