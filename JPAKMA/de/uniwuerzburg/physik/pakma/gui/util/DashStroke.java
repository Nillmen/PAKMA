//
//  DashStroke.java
//  jpakma
//
//  Created by Stefan Schoenberger on Tue Oct 14 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.util.*;


public class DashStroke implements Stroke {
    private String dashes = null;
    private BasicStroke stroke = null;

    public DashStroke( String dashes, float width ) {
        this( dashes, width, BasicStroke.CAP_BUTT,
              BasicStroke.JOIN_MITER, 10.0f, 0.0f );
    }
    
    public DashStroke( String dashes, float width, int cap, int join,
                       float miterlimit, float dash_phase ) {
        createStroke( width, cap, join, miterlimit, dashes, dash_phase );
    }

    protected Stroke createStroke( float width, int cap, int join,
                                   float miterlimit,
                                   String dashes, float dash_phase) {
        this.dashes = dashes;
        float[] dash = convertDashes( dashes, width );
        if ( dash!=null )
            stroke = new BasicStroke( width, cap, join, miterlimit,
                                      dash, dash_phase );
        else
            stroke = new BasicStroke( width, cap, join, miterlimit );
        return stroke;
    }

    protected float[] convertDashes( String dashes, float width ) {
        if ( dashes==null || dashes.length()<2 )
            return null;
        Vector v = new Vector( 10 );
        dashes = dashes+'!';
        char prev = 0;
        int len = 0;
        for ( int i=0; i<dashes.length(); i++ ) {
            char ch = dashes.charAt( i );
            if ( ch!=prev ) {
                if ( prev!=0 ) {
                    if ( prev==' ' && v.size()==0 )
                        v.add( new Float( 0.0f ) );
                    v.add( new Float( len*width*1.5f ) );
                }
                len = 0;
            }
            len += (ch=='-')?2:1;
            prev = ch;
        }
        float[] a = new float[v.size()];
        for ( int j = 0; j<a.length; j++ )
            a[j] = ((Float)v.get( j )).floatValue();
        return a;
    }

    public String getDashString() {
        return dashes;
    }
    
    public float[] getDashArray() {
        return stroke.getDashArray();
    }

    public float getDashPhase() {
        return stroke.getDashPhase();
    }

    public int getEndCap() {
        return stroke.getEndCap();
    }

    public int getLineJoin() {
        return stroke.getLineJoin();
    }

    public float getLineWidth() {
        return stroke.getLineWidth();
    }

    public float getMiterLimit() {
        return stroke.getMiterLimit();
    }

    public Shape createStrokedShape( Shape p ) {
        return stroke.createStrokedShape( p );
    }
}
