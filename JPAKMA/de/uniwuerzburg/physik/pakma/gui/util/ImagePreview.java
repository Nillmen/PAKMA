//
//  ImagePreview.java
//  jpakma
//
//  Created by Stefan Schoenberger on Wed Feb 26 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui.util;

import java.awt.*;
import java.net.*;
import javax.swing.*;


public class ImagePreview extends JPanel {
    public final static int DONT_SCALE_UP = 0x0001;
    private final static Color LIGHT_GRAY = new Color( 231, 231, 231 );
    private int options = 0;
    private int imageWidth = 0;
    private int imageHeight = 0;
    private ImageIcon thumbnail = null;

    public ImagePreview() {
        this( 0 );
    }

    public ImagePreview( int options ) {
        this.options = options;
    }

    public Dimension getPreferredSize() {
        return new Dimension( 80, 60 );
    }
    
    protected void loadImage( URL url ) {
        if ( url==null )
            return;
        thumbnail = new ImageIcon( url );
    }

    public void preview( URL url ) {
        if ( url==null )
            thumbnail = null;
        else
            loadImage( url );
        repaint();
    }

    public void preview( Image img ) {
        thumbnail = new ImageIcon( img );
    }
    
    public int getImageWidth() {
        return imageWidth;
    }

    public int getImageHeight() {
        return imageHeight;
    }
    
    public void paintComponent( Graphics g ) {
        int w = (int)getWidth();
        int h = (int)getHeight();
        Graphics2D g2d = (Graphics2D)g;

        g2d.setColor( LIGHT_GRAY );
        g2d.fillRect( 0, 0, w, h );

        if ( thumbnail!=null ) {
            Image img = thumbnail.getImage();
            int iw = imageWidth = img.getWidth( this );
            int ih = imageHeight = img.getHeight( this );
            double s = Math.min( w/(double)iw, h/(double)ih );
            if ( (options&DONT_SCALE_UP)!=0 )
                s = Math.min( s, 1.0 ); 
            int dw = (int)(iw*s);
            int dh = (int)(ih*s);
            int dx = (w-dw)/2;
            int dy = (h-dh)/2;
            if ( dx<0 )
                dx = 0;
            if ( dy<0 )
                dy = 0;
            g2d.drawImage( thumbnail.getImage(),
                           dx, dy, dx+dw, dy+dh, 0, 0, iw-1, ih-1,
                           this );
        } else {
            imageWidth = imageHeight = 0;
            g2d.setColor( Color.blue );
            g2d.drawLine( 0, 0, w, h );
            g2d.drawLine( w, 0, 0, h );
        }
    }
}
