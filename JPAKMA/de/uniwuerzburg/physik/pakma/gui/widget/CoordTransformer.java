//
//  CoordTransformer.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Oct 09 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.geom.*;

import de.uniwuerzburg.physik.pakma.model.*;

public class CoordTransformer {
    private final static CoordTransformer NULL = new CoordTransformer( null );
    private final static Transformer TRANSE_NIX = new NullTransformer();
    protected Transformer t = TRANSE_NIX;

    public CoordTransformer( WidgetModel model ) {
        t = createTransformation( model );
        if ( t==null )
            t = new NullTransformer();
    }

    protected Transformer createTransformation( WidgetModel wm ) {
        if ( wm==null )
            return TRANSE_NIX;
        CoordinateTransform ct = new CoordinateTransform( wm );

        double xrange = ct.getXRange();
        double yrange = ct.getYRange();
        double xscreen = ct.getXScreen();
        double yscreen = ct.getYScreen();
        double xcenter = ct.getXCenter();
        double ycenter = ct.getYCenter();
        if ( xrange==0.0 || yrange==0.0 )
            return TRANSE_NIX;
        else {
            AffineTransform tmp = new AffineTransform();
            tmp.translate( xcenter, ycenter );
            tmp.scale( xscreen/xrange, yscreen/yrange );
            /*
            System.out.println( "xrange="+xrange );
            System.out.println( "yrange="+yrange );
            System.out.println( "xscreen="+xscreen );
            System.out.println( "yscreen="+yscreen );
            System.out.println( "xcenter="+xcenter );
            System.out.println( "ycenter="+ycenter );
            */
            return new MatrixTransformer( tmp );
        }
    }

    public static CoordTransformer coordTransformer( WidgetModel model ) {
        if ( model==null )
            return NULL;
        String coord = model.getString( AnimWidgetBase.ATTR_COORDSYS, null );
        if ( coord==null )
            return NULL;
        Document doc = model.getDocument();
        if ( doc!=null )
            return new CoordTransformer( (WidgetModel)doc.get( coord ) );
        return NULL;
    }        
    
    /**
     * Transformiert in das Bildschirmkoordinatensystem
     **/
    public void convert( Point2D point ) {
        /*
        double x = point.getX();
        double y = point.getY();
        */
        t.convert( point );
        /*
        System.out.println( "converted "+x+"/"+y+" -> "+
                            point.getX()+"/"+point.getY() );
        */
    }

    /**
     * Transformiert in das Bildschirmkoordinatensystem; erzeugt ein neues
     * Point2D-Objekt.
     **/
    public Point2D translate( Point2D point ) {
        return t.translate( point );
    }
    
    // --------------------------------------------------------------------
    
    private interface Transformer {
        public void convert( Point2D point );
        public Point2D translate( Point2D point );
    }

    protected static class NullTransformer implements Transformer {
        public void convert( Point2D point ) {
        }

        public Point2D translate( Point2D point ) {
            return (Point2D)point.clone();
        }
    }

    protected static class MatrixTransformer implements Transformer {
        private final static AffineTransform IDENTITY = new AffineTransform();
        private AffineTransform t;

        public MatrixTransformer( AffineTransform t ) {
            this.t = t!=null?t:IDENTITY;
        }

        public void convert( Point2D point ) {
            t.transform( point, point );
        }

        public Point2D translate( Point2D point ) {
            return t.transform( point, null );
        }
    }
}
