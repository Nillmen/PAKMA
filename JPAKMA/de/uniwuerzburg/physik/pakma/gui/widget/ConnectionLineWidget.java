package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Graphics;
import java.awt.Rectangle;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;


public class ConnectionLineWidget extends ConnectionWidgetBase {
    private int snap = 3;
    protected WidgetModel fromModel, toModel;
    protected String fromKey, toKey;
    private int xFrom, yFrom, xTo, yTo;
    private int xArrow[];
    private int yArrow[];
    private final static int ARROW_HEIGHT = 10;
    private final static int ARROW_WIDTH = 5;

    public ConnectionLineWidget( WidgetModel connectionModel,
                                 WidgetModel fromModel, String fromKey,
                                 WidgetModel toModel, String toKey ) {
        this.fromModel = fromModel;
        this.fromKey = fromKey;
        this.toModel = toModel;
        this.toKey = toKey;
        if ( fromModel!=connectionModel )
            fromModel.addObserver( this );
        if ( fromModel!=toModel )
            toModel.addObserver( this );
        attachModel( connectionModel );

        // Wenn der Endpunkt kein ConnectionWidget ist, dann wird
        // eine Pfeilspitze gezeichnet
        Widget w = WidgetFactory.getPrototype( toModel.getClassName() );
        if ( !(w instanceof ConnectionWidget) ) {
            xArrow = new int[3];
            yArrow = new int[3];
        }
    }

    protected ConnectionLineWidget( WidgetModel fromModel,
                                    String fromKey ) {
        super( fromModel );
        this.fromModel = fromModel;
        this.fromKey = fromKey;
    }

    public void remove() {
        if ( fromModel!=null )
            fromModel.deleteObserver( this );
        if ( toModel!=null && fromModel!=toModel )
            toModel.deleteObserver( this );
        super.remove();
    }

    protected void paintBackground( Graphics g ) {
    }

    protected void paintBorder( Graphics g ) {
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        if ( isDebugMode() ) {
            g.setColor( Color.lightGray );
            g.drawRect( 0, 0, getWidth()-1, getHeight()-1 );
        }
        g.setColor( color );
        g.drawLine( xFrom, yFrom, xTo, yTo );
        if ( xArrow!=null )
            g.fillPolygon( xArrow, yArrow, 3 );
    }

    public boolean contains( int x, int y ) {
        // Seltsamerweise wird die contains()-Methode auch dann
        // aufgerufen, wenn der Punkt definitiv au�erhalb des bounding
        // rects liegt. Und da die Berechnung "Abstand Punkt zu
        // Vektor" etwas rechenintensiv ist, dr�ckt das leicht auf die
        // Performance <schnief> Deswegen wird dieser Check zuerst
        // durchgef�hrt...
        if ( isLocked() )
            return false;
        if ( x<0 || y<0 || x>getWidth() || y>getHeight() )
            return false;
        else {
            double d2;
            double l = Math.sqrt( (xTo-xFrom)*(xTo-xFrom)
                                  +(yTo-yFrom)*(yTo-yFrom) );
            if ( l<snap )
                d2 = 0.0;
            else
                d2 = ((x-xFrom)*(x-xFrom) + (y-yFrom)*(y-yFrom))
                    - Math.pow( ((x-xFrom)*(xTo-xFrom)
                                 + (y-yFrom)*(yTo-yFrom))/l, 2 );
            return d2<=snap*snap;
        }
    }

    protected void updateBounds( Point2D from, Point2D to ) {
        if ( from==null || to==null )
            setBounds( 0, 0, 0, 0 );
        else {
            if ( from.getX()<to.getX() ) {
                xFrom = (int)from.getX();
                xTo = (int)to.getX();
            } else {
                xTo = (int)from.getX();
                xFrom = (int)to.getX();
            }
            if ( from.getY()<to.getY() ) {
                yFrom = (int)from.getY();
                yTo = (int)to.getY();
            } else {
                yTo = (int)from.getY();
                yFrom = (int)to.getY();
            }

            Rectangle rect = new Rectangle( xFrom, yFrom,
                                            xTo-xFrom, yTo-yFrom );
            if ( xArrow!=null )
                rect.grow( ARROW_WIDTH+1, ARROW_WIDTH+1 );
            else
                rect.grow( 1, 1 );
            xFrom = (int)(from.getX()-rect.getX());
            yFrom = (int)(from.getY()-rect.getY());
            xTo = (int)(to.getX()-rect.getX());
            yTo = (int)(to.getY()-rect.getY());
            setBounds( rect );

            if ( xArrow!=null )
                updateArrow( from, to );
        }
        repaint();
    }

    protected void updateArrow( Point2D from, Point2D to ) {
        double dx = to.getX()-from.getX();
        double dy = to.getY()-from.getY();
        double l = Math.sqrt( dx*dx+dy*dy );
        double x1 = (to.getX()-getX())-dx/l*ARROW_HEIGHT;
        double y1 = (to.getY()-getY())-dy/l*ARROW_HEIGHT;
        double x2 = dy/l;
        double y2 = -dx/l;
        xArrow[0] = xTo;
        yArrow[0] = yTo;
        xArrow[1] = (int)(x1+x2*ARROW_WIDTH);
        yArrow[1] = (int)(y1+y2*ARROW_WIDTH);
        xArrow[2] = (int)(x1-x2*ARROW_WIDTH);
        yArrow[2] = (int)(y1-y2*ARROW_WIDTH);
    }

    protected Point2D getTerminalPosition( WidgetModel model, String key ) {
        Point2D p = model.getPoint( key );
        if ( p!=null ) {
            int width = model.getInt( WidgetModel.ATTR_WIDTH );
            int height = model.getInt( WidgetModel.ATTR_HEIGHT );
            int x = model.getInt( WidgetModel.ATTR_X );
            int y = model.getInt( WidgetModel.ATTR_Y );
            p = new Point2D.Double( x+p.getX()*width,
                                    y+p.getY()*height );
        }
        return p;
    }

    protected Point2D getPylonPosition( WidgetModel model, String key ) {
        Point2D p = model.getPoint( key );
        return p;
    }

    protected Point2D getPosition( WidgetModel model, String key ) {
        if ( getPanel()==null )
            return null;

        Widget w = WidgetFactory.getPrototype( model.getClassName() );
        Point2D p = null;
        if ( w instanceof ConnectionWidget )
            p = getPylonPosition( model, key );
        else if ( w instanceof Widget )
            p = getTerminalPosition( model, key );
        return p;
    }

    protected void update( Observable o ) {
        super.update( o );

        if ( o==fromModel || o==toModel || o==getModel() )
            updateBounds( getPosition( fromModel, fromKey ),
                          getPosition( toModel, toKey ) );
    }

    public boolean hasPropertyDialog() {
        return false;
    }
    
    public ContextMenu getContextMenu() {
        ContextMenu m = new ContextMenu( this );
        m.add( LT( "Change color..." ), new ChangeColorAction() );
        m.add( LT( "Remove connection" ), new CutAction() );
        m.add( LT( "Insert pylon" ), new InsertPylonAction() );
        return m;
    }

    public String getFromKey() {
        return fromKey;
    }

    public WidgetModel getFromModel() {
        return fromModel;
    }

    public String getToKey() {
        return toKey;
    }

    public WidgetModel getToModel() {
        return toModel;
    }

    
}
