package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import java.awt.image.*;
import java.net.*;
import javax.swing.ImageIcon;

public class ResourceIcon extends ImageIcon {
    private static BufferedImage nullImg = null;

    public ResourceIcon( String filename ) {
        Image img = null;

        URL url = Application.getResource( filename );
        if ( url!=null )
            img = Toolkit.getDefaultToolkit().getImage( url );
        if ( img==null )
            System.err.println( "ResourceIcon: getImage failed for "+url );
        setImage( img==null?getDefaultIcon():img );
    }

    protected Image getDefaultIcon() {
        if ( nullImg==null )
            nullImg = new BufferedImage( 24, 24,
                                         BufferedImage.TYPE_INT_RGB );
        return nullImg;
    }
}
