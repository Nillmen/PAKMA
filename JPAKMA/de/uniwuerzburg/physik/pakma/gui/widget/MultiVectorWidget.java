//
//  MultiVectorWidget.java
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
import java.awt.geom.Line2D;
import java.awt.geom.Point2D;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;


/**
 *
 * MultiVectorWidget
 *
 * Vektorkamm
 *
 * @version $Revision: 1.24 $
 **/

public class MultiVectorWidget extends MultiVectorWidgetBase {
    public final static String ATTR_ALIGNMENT = "alignment";
    public final static String ATTR_FROM_X = "x1";
    public final static String ATTR_FROM_Y = "y1";
    public final static String ATTR_TO_X = "x2";
    public final static String ATTR_TO_Y = "y2";
    public final static String ATTR_FOOT_LINE = "footLine";
    public final static String ATTR_HEAD_LINE = "headLine";
    public final static String ATTR_FOOT_COLOR = "footColor";
    public final static String ATTR_HEAD_COLOR = "headColor";

    protected double xFrom = 0.0;
    protected double yFrom = 0.0;
    protected double xTo = 0.0;
    protected double yTo = 0.0;
    protected int count = -1;
    protected boolean relative = false;
    protected int alignment = 0;
    protected Position position[] = null;
    protected Color col[] = null;
    protected boolean footLine = true;
    protected boolean headLine = false;
    protected Color headColor = Color.red;
    protected Color footColor = Color.black;
    protected VectorShape line = new LineVectorShape( weight );
    protected VectorShape arrow = new SimpleVectorShape( weight );
    
    public MultiVectorWidget( WidgetModel model ) {
        super( model );
    }

    public MultiVectorWidget() {
        super();
    }

    public Dimension getPreferredSize( int size ) {
        return new Dimension( 50, 10 );
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        if ( pos==null )
            pos = new Point( 0, 0 );
        if ( size==null )
            size = getPreferredSize( 0 );
        wm.setDouble( ATTR_FROM_X, pos.getX() );
        wm.setDouble( ATTR_FROM_Y, pos.getY()+size.getHeight() );
        wm.setDouble( ATTR_TO_X, pos.getX()+size.getWidth() );
        wm.setDouble( ATTR_TO_Y, pos.getY()+size.getHeight() );
        wm.setColor( ATTR_FOOT_COLOR, Color.black );
        wm.setColor( ATTR_HEAD_COLOR, Color.red );
        wm.setBoolean( ATTR_RELATIVE, true );
        wm.setInt( ATTR_COUNT, 5 );
        wm.setDouble( PREFIX_LENGTH, 50.0 );
    }

    protected void update( Observable o ) {
        xFrom = model.getDouble( ATTR_FROM_X );
        yFrom = model.getDouble( ATTR_FROM_Y );
        xTo = model.getDouble( ATTR_TO_X );
        yTo = model.getDouble( ATTR_TO_Y );
        relative = model.getBoolean( ATTR_REL_ANGLES );
        relative = model.getBoolean( ATTR_RELATIVE, relative );
        alignment = model.getInt( ATTR_ALIGNMENT, 0 );
        footLine = model.getBoolean( ATTR_FOOT_LINE, true );
        headLine = model.getBoolean( ATTR_HEAD_LINE, false );
        int c = model.getInt( ATTR_COUNT );
        if ( c<0 )
            c = 0;
        if ( c!=count ) {
            count = c;
            position = new Position[count];
            col = new Color[count+2];
        }

        double rDefault = model.getDouble( PREFIX_LENGTH );
        double phiDefault = model.getDouble( PREFIX_ANGLE );
        for ( int i=0; i<count; i++ ) {
            boolean rel = model.getBoolean( PREFIX_RELATIVE+i, relative );
            String posx = ATTR_POS_X+i;
            String posy = ATTR_POS_Y+i;
            if ( model.contains( posx ) || model.contains( posy ) ) {
                double x = model.getDouble( posx );
                double y = model.getDouble( posy );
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
        col[count] = model.getColor( ATTR_FOOT_COLOR, footColor );
        col[count+1] = model.getColor( ATTR_HEAD_COLOR, headColor );
        super.update( o );
    }

    protected void setWeight( int w ) {
        if ( w!=weight ) {
            arrow = createShape( style, w );
            line = new LineVectorShape( w );
        }
        super.setWeight( w );
    }

    protected void setStyle( int s ) {
        if ( style!=s ) {
            arrow = createShape( s, weight );
        }
        super.setStyle( s );
    }

    protected CompoundShape updateShape() {
        CompoundShape cs = new CompoundShape();
        CoordTransformer ct = CoordTransformer.coordTransformer( model );
        Point2D pFrom = new Point2D.Double();
        Point2D pTo = new Point2D.Double();
        double dx = xTo - xFrom;
        double dy = yTo - yFrom;
        double divisions;
        double offset;
        PolylineVectorShape hlShape;

        if ( count<2 || alignment==0 ) {
            divisions = count-1;
            offset = 0.0;
        } else {
            divisions = count;
            offset = 0.5;
        }
        
        // Spitzenline
        if ( headLine )
            hlShape = new PolylineVectorShape( weight );
        else
            hlShape = null;

        // bx,by = Einheitsvektor der Fussline
        double bx = xTo - xFrom;
        double by = yTo - yFrom;
        double bl = Math.sqrt( bx*bx + by*by );

        if ( bl==0.0 ) {
            return super.updateShape();
        } else {
            bx /= bl;
            by /= bl;
        }

        // nx,ny = Normale auf der Fusslinie
        double nx = by;
        double ny = -bx;

        for ( int i=0; i<count; i++ ) {
            double xf = xFrom+(dx*(i+offset))/divisions;
            double yf = yFrom+(dy*(i+offset))/divisions;
            double xt, yt, len;
            Position p = position[i];
            boolean rel = p.isRelative();
            if ( p instanceof PolarPos ) {
                PolarPos pp = (PolarPos)p;
                double angle = pp.getPhi();
                len = pp.getR();
                if ( rel ) {
                    double x = nx*len;
                    double y = ny*len;
                    double co = Math.cos( angle );
                    double si = Math.sin( angle );
                    xt = xf + (x*co+y*si);
                    yt = yf + (-x*si+y*co);
                } else {
                    xt = xf + len*Math.cos( angle );
                    yt = yf - len*Math.sin( angle );
                }
            } else {
                CartesianPos cp = (CartesianPos)p;
                if ( rel ) {
                    xt = xf + cp.getX();
                    yt = yf + cp.getY();
                } else {
                    xt = cp.getX();
                    yt = cp.getY();
                }
                double xl = xt-xf;
                double yl = yt-yf;
                len = Math.sqrt( xl*xl+yl*yl );
            }
            pFrom.setLocation( xf, yf ); ct.convert( pFrom );
            pTo.setLocation( xt, yt ); ct.convert( pTo );
            cs.add( arrow.generateShape( pFrom.getX(), pFrom.getY(),
                                         pTo.getX(), pTo.getY() ) );
            if ( hlShape!=null )
                hlShape.add( xt, yt );
        }
        if ( footLine ) {
            pFrom.setLocation( xFrom, yFrom ); ct.convert( pFrom );
            pTo.setLocation( xTo, yTo ); ct.convert( pTo );
            cs.add( line.generateShape( pFrom.getX(), pFrom.getY(),
                                        pTo.getX(), pTo.getY() ) );
        } else
            cs.add( null );
        if ( hlShape!=null )
            cs.add( hlShape.generateShape() );
        return cs;
    }

    protected Color getShapeColor( int i ) {
        return col[i];
    }    

    protected CompoundShape updateDesignShape() {
        CompoundShape cs = null;
        if ( !footLine ) {
            CoordTransformer ct = CoordTransformer.coordTransformer( model );
            Point2D pFrom = new Point2D.Double( xFrom, yFrom );
            Point2D pTo = new Point2D.Double( xTo, yTo );
            cs = new CompoundShape();
            ct.convert( pFrom );
            ct.convert( pTo );
            cs.add( new Line2D.Double( pFrom.getX(), pFrom.getY(),
                                       pTo.getX(), pTo.getY() ) );
        }
        if ( DEBUG ) {
            if ( cs==null )
                cs = new CompoundShape();
            cs.add( new Rectangle( (int)(xFrom-weight-2), (int)(yFrom-weight-2),
                                   2*weight+4, 2*weight+4 ) );
            cs.add( new Rectangle( (int)(xTo-weight-2), (int)(yTo-weight-2),
                                   2*weight+4, 2*weight+4 ) );
        }
        return cs;
    }
    
    // tut einem im Herz weh, aber da es leider kein einheitliches MoveCommand fuer alle Widgets gibt
    // muss diese Methode hier ueberschrieben werden...
    protected Command keyboardMove( int dx, int dy, boolean speedup ) {
        if ( speedup ) {
            dx *= 10;
            dy *= 10;
        }
        dx += (int)getModel().getDouble( ATTR_FROM_X );
        dy += (int)getModel().getDouble( ATTR_FROM_Y );
        return getMoveCommand( getModel(), dx, dy );
    }

    public WidgetModifier getMoveModifier() {
        return new MultiVectorModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return getMoveModifier();
    }

    public Command getMoveCommand( WidgetModel wm,
                                   double x, double y ) {
        double xFrom = model.getDouble( ATTR_FROM_X );
        double yFrom = model.getDouble( ATTR_FROM_Y );
        double xTo = model.getDouble( ATTR_TO_X );
        double yTo = model.getDouble( ATTR_TO_Y );
        return new ResizeMultiVectorCommand( wm,
                                             new Point2D.Double( x, y ),
                                             new Point2D.Double( x+xTo-xFrom,
                                                                 y+yTo-yFrom ) );
    }

    public Command getMoveCenterCommand( WidgetModel wm,
                                         double x, double y ) {
        double xFrom = model.getDouble( ATTR_FROM_X );
        double yFrom = model.getDouble( ATTR_FROM_Y );
        double xTo = model.getDouble( ATTR_TO_X );
        double yTo = model.getDouble( ATTR_TO_Y );
        double xCenter = xFrom+(xTo-xFrom)*0.5;
        double yCenter = yFrom+(yTo-yFrom)*0.5;
        double dx = x-xCenter;
        double dy = y-yCenter;
        return new ResizeMultiVectorCommand( wm,
                                             new Point2D.Double( xFrom+dx, yFrom+dy ),
                                             new Point2D.Double( xTo+dx, yTo+dy ) );
    }

    public Command getResizeCommand( WidgetModel wm,
                                     double w, double h ) {
        double xFrom = model.getDouble( ATTR_FROM_X );
        double yFrom = model.getDouble( ATTR_FROM_Y );
        return new ResizeMultiVectorCommand( wm,
                                             null,
                                             new Point2D.Double( xFrom+w, yFrom+h ) );
    }

    public PropertyDialog createPropertyDialog() {
        PropertyDialog pd = new PropertyDialog( getModel() );
        pd.addSheet( new MultiVectorPropSheet( pd, LT( "General" ) ),
                     PropertyDialog.FRONT );
        pd.addSheet( new MultiVectorElementsSheet( pd, LT( "Vectors" ) ) );
        pd.addSheet( new CoordinateSystemSheet( pd, LT( "Coordinate system" ) ) );
        return pd;
    }

    protected String getBoundsScript( WidgetModel wm ) {
        if ( wm == null )
            return null;
        String w = "<"+wm.getName()+">";
        String x1 = wm.getString( ATTR_FROM_X+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String y1 = wm.getString( ATTR_FROM_Y+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String x2 = wm.getString( ATTR_TO_X+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String y2 = wm.getString( ATTR_TO_Y+PropertyDialogSheet.SCRIPT_SUFFIX, null );
        String s = null;
        if ( x1!=null )
            s = addLine( s, w+".setAttr( \"x1\", "+x1+" );" );
        if ( y1!=null )
            s = addLine( s, w+".setAttr( \"y1\", "+y1+" );" );
        if ( x2!=null )
            s = addLine( s, w+".setAttr( \"x2\", "+x2+" );" );
        if ( y2!=null )
            s = addLine( s, w+".setAttr( \"y2\", "+y2+" );" );

        String ss = super.getBoundsScript( wm );
        if ( ss!=null )
            s = addLine( s, ss );

        if ( hasScript( wm, "colorrfoot" ) || hasScript( wm, "colorgfoot" )
             || hasScript( wm, "colorbfoot" ) || hasScript( wm, "colorafoot" ) ) {
            Color c = wm.getColor( ATTR_FOOT_COLOR );
            String cr = getAttributeOrScript( wm, "colorrfoot", String.valueOf( c.getRed() ) ).trim();
            String cg = getAttributeOrScript( wm, "colorgfoot", String.valueOf( c.getGreen() ) ).trim();
            String cb = getAttributeOrScript( wm, "colorbfoot", String.valueOf( c.getBlue() ) ).trim();
            String ca = getAttributeOrScript( wm, "colorafoot", String.valueOf( c.getAlpha() ) ).trim();
            s = addLine( s, w+".setColor( "+cr+", "+cg+", "+cb+", "+ca
                         +", \""+ATTR_FOOT_COLOR+"\" );" );
        }
        if ( hasScript( wm, "colorrhead" ) || hasScript( wm, "colorghead" )
             || hasScript( wm, "colorbhead" ) || hasScript( wm, "colorahead" ) ) {
            Color c = wm.getColor( ATTR_HEAD_COLOR );
            String cr = getAttributeOrScript( wm, "colorrhead", String.valueOf( c.getRed() ) ).trim();
            String cg = getAttributeOrScript( wm, "colorghead", String.valueOf( c.getGreen() ) ).trim();
            String cb = getAttributeOrScript( wm, "colorbhead", String.valueOf( c.getBlue() ) ).trim();
            String ca = getAttributeOrScript( wm, "colorahead", String.valueOf( c.getAlpha() ) ).trim();
            s = addLine( s, w+".setColor( "+cr+", "+cg+", "+cb+", "+ca
                         +", \""+ATTR_HEAD_COLOR+"\" );" );
        }
        return s;
    }    
}
