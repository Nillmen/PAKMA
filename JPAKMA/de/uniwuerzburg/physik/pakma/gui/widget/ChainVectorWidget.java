//
//  ChainVectorWidget.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Apr 23 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 *
 * ChainVectorWidget
 *
 * Vektorkette
 *
 * @version $Revision: 1.20 $
 **/

public class ChainVectorWidget extends MultiVectorWidgetBase {
    public final static String ATTR_SUM_VECTOR = "sumVector";
    public final static String ATTR_SUM_COLOR = "sumColor";

    protected double xPos = 0.0;
    protected double yPos = 0.0;
    protected int count = -1;
    protected boolean relative = false;
    protected boolean sumVector = false;
    protected Color col[] = null;
    protected Color sumColor = Color.red;
    protected VectorShape arrow = new SimpleVectorShape( weight );
    protected Position position[] = null;
    
    public ChainVectorWidget( WidgetModel model ) {
        super( model );
    }

    public ChainVectorWidget() {
        super();
    }

    public Dimension getPreferredSize( int size ) {
        return new Dimension( 10, 10 );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        if ( pos==null )
            pos = new Point( 0, 0 );
        if ( size==null )
            size = getPreferredSize( 0 );
        wm.setDouble( ATTR_POS_X, pos.getX() );
        wm.setDouble( ATTR_POS_Y, pos.getY()+size.getHeight()/2 );
        wm.setBoolean( ATTR_RELATIVE, true );
        wm.setInt( ATTR_COUNT, 3 );
        wm.setDouble( PREFIX_LENGTH, 40.0 );
        wm.setDouble( PREFIX_ANGLE, 0.393 );
    }

    protected void update( Observable o ) {
        xPos = model.getDouble( ATTR_POS_X );
        yPos = model.getDouble( ATTR_POS_Y );
        int c = model.getInt( ATTR_COUNT );
        if ( c<0 )
            c = 0;
        relative = model.getBoolean( ATTR_REL_ANGLES );
        relative = model.getBoolean( ATTR_RELATIVE, relative );
        sumVector = model.getBoolean( ATTR_SUM_VECTOR );
        if ( c!=count ) {
            count = c;
            position = new Position[count];
            col = new Color[count+1];
        }
        double rDefault = model.getDouble( PREFIX_LENGTH, 25 );
        double phiDefault = model.getDouble( PREFIX_ANGLE );
        for ( int i=0; i<count; i++ ) {
            boolean rel = model.getBoolean( PREFIX_RELATIVE+i, relative );
            String posx = ATTR_POS_X+i;
            String posy = ATTR_POS_Y+i;
            if ( model.contains( posx ) || model.contains( posy ) ) {
                double x = model.getDouble( posx, xPos );
                double y = model.getDouble( posy, yPos );
                if ( position[i] instanceof CartesianPos )
                    position[i].setPos( x, y, rel );
                else
                    position[i] = new CartesianPos( x, y, rel );
            } else {
                double r = model.getDouble( PREFIX_LENGTH+i, rDefault );
                double phi = model.getDouble( PREFIX_ANGLE+i, phiDefault );
                if ( position[i] instanceof PolarPos )
                    position[i].setPos( r, phi, rel );
                else
                    position[i] = new PolarPos( r, phi, rel );
            }
            col[i] = model.getColor( PREFIX_COLOR+i, color );
        }
        col[count] = model.getColor( ATTR_SUM_COLOR, color );
        super.update( o );
    }

    protected void setWeight( int w ) {
        if ( w!=weight )
            arrow = createShape( style, w );
        super.setWeight( w );
    }

    protected void setStyle( int s ) {
        if ( style!=s ) {
            arrow = createShape( s, weight );
        }
        super.setStyle( s );
    }
    
    protected CompoundShape updateShape() {
        CoordTransformer ct = CoordTransformer.coordTransformer( model );
        CompoundShape cs = new CompoundShape();
        PosState ps = new PosState( xPos, yPos, 0.0, ct );
        for ( int i=0; i<count; i++ ) {
            Position p = position[i];
            cs.add( p.generateShape( arrow, ps ) );
        }
        if ( sumVector && count>0 ) {
            Point2D pFrom = new Point2D.Double( xPos, yPos );
            Point2D pTo = new Point2D.Double( ps.getX(), ps.getY() );
            ct.convert( pFrom );
            ct.convert( pTo );
            cs.add( arrow.generateShape( pFrom.getX(), pFrom.getY(),
                                         pTo.getX(), pTo.getY() ) );
        }
        return cs;
    }

    protected CompoundShape updateDesignShape() {
        CoordTransformer ct = CoordTransformer.coordTransformer( model );
        CompoundShape cs = new CompoundShape();
        Point2D p = new Point2D.Double( xPos, yPos );
        ct.convert( p );
        cs.add( new Rectangle( (int)(p.getX()-weight-2),
                               (int)(p.getY()-weight-2),
                               2*weight+4, 2*weight+4 ) );
        return cs;
    }

    public boolean contains( int x, int y ) {
        if ( isLocked() )
            return false;
        double r = Math.max( weight, 3 );
        if ( Math.abs( x-xPos )<r && Math.abs( y-yPos )<r )
            return true;
        else
            return super.contains( x, y );
    }
        
    protected Color getShapeColor( int i ) {
        return col[i];
    }

    // tut einem im Herz weh, aber da es leider kein einheitliches MoveCommand fuer alle Widgets gibt
    // muss diese Methode hier ueberschrieben werden...
    protected Command keyboardMove( int dx, int dy, boolean speedup ) {
        if ( speedup ) {
            dx *= 10;
            dy *= 10;
        }
        dx += (int)getModel().getDouble( ATTR_POS_X );
        dy += (int)getModel().getDouble( ATTR_POS_Y );
        return getMoveCommand( getModel(), dx, dy );
    }

    public WidgetModifier getMoveModifier() {
        return new ChainVectorModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return getMoveModifier();
    }

    public Command getMoveCommand( WidgetModel wm, double x, double y ) {
        return new MoveChainVectorCommand( wm, new Point2D.Double( x, y ) );
    }

    public Command getMoveCenterCommand( WidgetModel wm, double x, double y ) {
        return getMoveCommand( wm, x, y );
    }

    public Command getResizeCommand( WidgetModel wm,
                                     double w, double h ) {
        return null;
    }

    public PropertyDialog createPropertyDialog() {
        PropertyDialog pd = new PropertyDialog( getModel() );
        pd.addSheet( new ChainVectorPropSheet( pd, LT( "General" ) ),
                     PropertyDialog.FRONT );
        pd.addSheet( new MultiVectorElementsSheet( pd, LT( "Vectors" ) ) );
        pd.addSheet( new CoordinateSystemSheet( pd, LT( "Coordinate system" ) ) );
        return pd;
    }

    protected String getBoundsScript( WidgetModel wm ) {
        if ( wm == null )
            return null;
        String w = "<"+wm.getName()+">";
        String x = wm.getString( ATTR_POS_X+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String y = wm.getString( ATTR_POS_Y+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String s = null;
        if ( x!=null )
            s = addLine( s, w+".setAttr( \"posx\", "+x+" );" );
        if ( y!=null )
            s = addLine( s, w+".setAttr( \"posy\", "+y+" );" );
        
        String ss = super.getBoundsScript( wm );
        if ( ss!=null )
            s = addLine( s, ss );

        if ( hasScript( wm, "colorrSum" ) || hasScript( wm, "colorgSum" )
             || hasScript( wm, "colorbSum" ) || hasScript( wm, "coloraSum" ) ) {
            Color c = wm.getColor( ATTR_SUM_COLOR );
            String cr = getAttributeOrScript( wm, "colorrSum", String.valueOf( c.getRed() ) ).trim();
            String cg = getAttributeOrScript( wm, "colorgSum", String.valueOf( c.getGreen() ) ).trim();
            String cb = getAttributeOrScript( wm, "colorbSum", String.valueOf( c.getBlue() ) ).trim();
            String ca = getAttributeOrScript( wm, "coloraSum", String.valueOf( c.getAlpha() ) ).trim();
            s = addLine( s, w+".setColor( "+cr+", "+cg+", "+cb+", "+ca
                         +", \""+ATTR_SUM_COLOR+"\" );" );
        }
        return s;
    }    
}
