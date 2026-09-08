//
//  LineLayout.java
//
//
//  LineLayout.java
//
//  Created by Stefan Schoenberger on Thu Sep 05 2002.
//  Copyright (c) 2003 Stefan Schoenberger <sschoen@sigma.de>. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.util.*;

public class LineLayout implements LayoutManager, LayoutManager2 {
    private LayoutContainer components = new LayoutContainer();

    public final static Constraint FIXED = new Constraint();
    public final static Constraint FILL = new Constraint( 1.0 );
    
    public LineLayout() {
    }

    public static Constraint createFillConstraint( double weight ) {
        return new Constraint( weight<=0.0?1.0:weight );
    }
    
    public void addLayoutComponent( String name, Component comp ) {
        addLayoutComponent( comp, FIXED );
        throw new RuntimeException( "not supported" );
    }

    public void addLayoutComponent( Component comp, Object constraints ) {
        if ( constraints==null || !(constraints instanceof Constraint) )
            constraints = FIXED;
        components.add( comp, (Constraint)constraints );
    }
    
    public void removeLayoutComponent( Component comp ) {
        components.remove( comp );
    }

    public Dimension maximumLayoutSize( Container target ) {
        return target.getMaximumSize();
    }

    public float getLayoutAlignmentX( Container target ) {
        return 0.0f;
    }

    public float getLayoutAlignmentY( Container target ) {
        return 0.0f;
    }

    public void invalidateLayout( Container target ) {
    }

    private Dimension calculatePreferredSize() {
        int nComps = components.size();
        int preferredWidth = 0;
        int preferredHeight = 0;

        for ( int i = 0; i < nComps; i++ ) {
            LayoutItem li = components.get( i );
            if ( li.isVisible() ) {
                Dimension d = li.getPreferredSize();
                preferredWidth += d.width;
                preferredHeight = Math.max( d.height, preferredHeight );
            }
        }
        
        return new Dimension( preferredWidth, preferredHeight );
    }

    private Dimension calculateMinimumSize() {
        int nComps = components.size();
        int minWidth = 0;
        int minHeight = 0;

        for ( int i = 0; i < nComps; i++ ) {
            LayoutItem li = components.get( i );
            if ( li.isVisible() ) {
                Dimension d = li.getMinimumSize();
                minWidth += d.width;
                minHeight = Math.max( d.height, minHeight );
            }
        }

        return new Dimension( minWidth, minHeight );
    }
    
    public Dimension preferredLayoutSize( Container parent ) {
        Dimension dim = calculatePreferredSize();

        Insets insets = parent.getInsets();
        dim.width += insets.left + insets.right;
        dim.height += insets.top + insets.bottom;

        return dim;
    }

    public Dimension minimumLayoutSize( Container parent ) {
        Dimension dim = calculateMinimumSize();

        Insets insets = parent.getInsets();
        dim.width += insets.left + insets.right;
        dim.height += insets.top + insets.bottom;

        return dim;
    }

    public void layoutContainer( Container parent ) {
        Insets insets = parent.getInsets();
        int maxWidth = parent.getSize().width - (insets.left + insets.right);
        int maxHeight = parent.getSize().height - (insets.top + insets.bottom);
        int nComps = components.size();
        double weightSum = 0.0;
        int fixedWidth = 0;
        int preferredHeight = 0;
        for ( int i=0; i<nComps; i++ ) {
            LayoutItem li = components.get( i );
            if ( li.isVisible() ) {
                Dimension d = li.getPreferredSize();
                if ( li.isFlexible() ) {
                    weightSum += li.getWeight();
                } else {
                    fixedWidth += d.width;
                }
                li.width = d.width;
                preferredHeight = Math.max( d.height,
                                            preferredHeight );
            } else {
                li.width = li.height = 0;
            }
        }
        if ( maxWidth>fixedWidth ) {
            int totalWidth = 0;
            int flexCount = 0;
            double space = (maxWidth-fixedWidth)/weightSum;
            for ( int i=0; i<nComps; i++ ) {
                LayoutItem li = components.get( i );
                if ( li.isVisible() ) {
                    if ( li.isFlexible() ) {
                        li.width = (int)(space*li.getWeight());
                        flexCount += 1;
                    }
                    totalWidth += li.width;
                }
            }
            int roundedOff = maxWidth-totalWidth;
            if ( roundedOff>0 && flexCount>0 ) {
                for ( int i=nComps-1; i>=0; i-- ) {
                    LayoutItem li = components.get( i );
                    if ( li.isVisible() ) {
                        li.width += roundedOff;
                        break;
                    }
                }
            }
        }
        int x = insets.left;
        int y = insets.top;
        for ( int i = 0 ; i < nComps ; i++ ) {
            LayoutItem li = components.get( i );
            if ( li.isVisible() ) {
                li.setBounds( x, y, li.width, preferredHeight );
                x += li.width;
            }
        }
    }

    public String toString() {
        return getClass().getName();
    }

    // -----------------------------------------------------------------

    public static class Constraint {
        public boolean flexible;
        public double weight;

        public Constraint() {
            this( false, 1.0 );
        }

        public Constraint( double weight ) {
            this( true, weight );
        }

        private Constraint( boolean flexible, double weight ) {
            this.flexible = flexible;
            this.weight = weight;
        }

        public boolean isFlexible() {
            return flexible;
        }

        public double getWeight() {
            return weight;
        }
    }
}

class LayoutItem {
    private LineLayout.Constraint constraint;
    private Component component;
    protected int width;
    protected int height;

    public LayoutItem( Component comp, LineLayout.Constraint constraint ) {
        this.component = comp;
        this.constraint = constraint;
    }

    public Component getComponent() {
        return component;
    }

    public boolean isVisible() {
        return component.isVisible();
    }

    public Dimension getPreferredSize() {
        return component.getPreferredSize();
    }

    public Dimension getMinimumSize() {
        return component.getMinimumSize();
    }
    
    public boolean isFlexible() {
        return constraint.isFlexible();
    }

    public double getWeight() {
        return constraint.getWeight();
    }

    public void setBounds( int x, int y, int w, int h ) {
        component.setBounds( x, y, w, h );
    }
}

class LayoutContainer {
    private Hashtable index = new Hashtable();
    private Vector items = new Vector();

    public void add( Component component, LineLayout.Constraint constraint ) {
        LayoutItem i = new LayoutItem( component, constraint );
        index.put( component, i );
        items.add( i );
    }

    public void remove( Component component ) {
        LayoutItem i = (LayoutItem)index.get( component );
        if ( i!=null ) {
            index.remove( component );
            items.remove( i );
        }
    }

    public int size() {
        return items.size();
    }
    
    public LayoutItem get( int i ) {
        if ( i>=0 && i<items.size() )
            return (LayoutItem)items.get( i );
        else
            return null;
    }
}
