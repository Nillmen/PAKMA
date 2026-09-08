//
//  ChainVectorModifier.java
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

public class ChainVectorModifier extends WidgetModifier {
    protected final static int HANDLE_HEIGHT = 12;
    protected final static int HANDLE_WIDTH = 12;
    protected final static int X_OFFSET = HANDLE_WIDTH/2;
    protected final static int Y_OFFSET = HANDLE_HEIGHT/2;
    protected double xPos, yPos;
    protected int weight;

    public ChainVectorModifier( Widget widget ) {
        this( widget, Color.black );
    }

    public ChainVectorModifier( Widget widget, Color c ) {
        super( widget, c );
        setBounds( getX()-X_OFFSET, getY()-Y_OFFSET,
                   getWidth()+HANDLE_WIDTH, getHeight()+HANDLE_HEIGHT );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        Graphics2D g2d = (Graphics2D)g;
        g2d.transform( AffineTransform.getTranslateInstance( -getX(), -getY() ) );
        g2d.setColor( color );
        g2d.fillRect( (int)xPos-X_OFFSET, (int)yPos-Y_OFFSET, HANDLE_WIDTH, HANDLE_HEIGHT );
    }

    public int getHotSpot( int x, int y ) {
        if ( !widget.isResizeable() )
            return SPOT_NONE;
        return SPOT_CENTER;
    }

    public Rectangle getChildBounds( Rectangle rect ) {
        // wird nicht verwendet
        return rect;
    }

    public Point2D getPos() {
        return new Point2D.Double( xPos, yPos );
    }

    public ControlStrategy getControl() {
        return new MoveChainVectorControl();
    }

    protected void update( Observable o ) {
        WidgetModel model = widget.getModel();
        xPos = model.getDouble( ChainVectorWidget.ATTR_POS_X );
        yPos = model.getDouble( ChainVectorWidget.ATTR_POS_Y );
        weight = model.getInt( ChainVectorWidget.ATTR_WEIGHT );
        setBounds( (int)(xPos-X_OFFSET), (int)(yPos-Y_OFFSET),
                   HANDLE_WIDTH, HANDLE_HEIGHT );
    }
}
