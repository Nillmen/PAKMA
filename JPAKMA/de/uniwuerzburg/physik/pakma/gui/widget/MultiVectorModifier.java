//
//  MultiVectorModifier.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu May 15 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.util.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.control.*;

public class MultiVectorModifier extends WidgetModifier {
    protected final static int HANDLE_HEIGHT = 12;
    protected final static int HANDLE_WIDTH = 12;
    protected final static int X_OFFSET = HANDLE_WIDTH/2;
    protected final static int Y_OFFSET = HANDLE_HEIGHT/2;
    protected double xFrom, xTo, yFrom, yTo;
    protected int weight;

    public MultiVectorModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public MultiVectorModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        g2d.transform( AffineTransform.getTranslateInstance( -getX(), -getY() ) );
        g2d.setColor( color );
        g2d.fillRect( (int)xFrom-X_OFFSET, (int)yFrom-Y_OFFSET, HANDLE_WIDTH, HANDLE_HEIGHT );
        g2d.fillRect( (int)xTo-X_OFFSET, (int)yTo-Y_OFFSET, HANDLE_WIDTH, HANDLE_HEIGHT );
    }

    public int getHotSpot( int x, int y ) {
        if ( !widget.isResizeable() )
            return SPOT_NONE;

        double px = x+getX();
        double py = y+getY();
        double r = HANDLE_HEIGHT/2.0;

        if ( Math.abs( px-xFrom )<r && Math.abs( py-yFrom )<r )
            return SPOT_UPPER_LEFT;
        else if ( Math.abs( px-xTo )<r && Math.abs( py-yTo )<r ) {
            return SPOT_UPPER_RIGHT;
        }

        // Abstand Aufpunkt zur Verbindungslinie
        double bx = xTo-xFrom;
        double by = yTo-yFrom;
        double tx = px-xFrom;
        double ty = py-yFrom;
        double d = Math.abs( (bx*ty-by*tx) ) / Math.sqrt( bx*bx+by*by );
        double dm = Math.max( HANDLE_HEIGHT/4, weight );
        return d<=dm?SPOT_CENTER:SPOT_NONE;
    }

    public Point2D getFrom() {
        return new Point2D.Double( xFrom, yFrom );
    }

    public Point2D getTo() {
        return new Point2D.Double( xTo, yTo );
    }

    public Rectangle getChildBounds( Rectangle rect ) {
        // wird nicht verwendet
        return rect;
    }

    public ControlStrategy getControl() {
        return new ResizeMultiVectorControl();
    }

    protected void update( Observable o ) {
        WidgetModel model = widget.getModel();
        xFrom = model.getDouble( MultiVectorWidget.ATTR_FROM_X );
        yFrom = model.getDouble( MultiVectorWidget.ATTR_FROM_Y );
        xTo = model.getDouble( MultiVectorWidget.ATTR_TO_X );
        yTo = model.getDouble( MultiVectorWidget.ATTR_TO_Y );
        weight = model.getInt( MultiVectorWidget.ATTR_WEIGHT );
        Rectangle r = new Rectangle( new Point( (int)xFrom, (int)yFrom ) );
        r.add( (int)xTo, (int)yTo );
        setBounds( r.x-X_OFFSET, r.y-Y_OFFSET,
                   r.width+HANDLE_WIDTH, r.height+HANDLE_HEIGHT );
    }
}
