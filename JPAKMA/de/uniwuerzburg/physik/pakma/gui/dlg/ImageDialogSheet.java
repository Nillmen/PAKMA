package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import java.net.URL;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.convert.*;


public class ImageDialogSheet extends PropertyDialogSheet
{
    private JFileChooser fc = new JFileChooser();
    private ImagePreview ip = new ImagePreview();
    private JButton bImageChooser = new JButton( LT( "Load image..." ) );
    private JButton bRemoveImage = new JButton( LT( "Remove image") );
    private JCheckBox cbScale = new JCheckBox( LT( "Scale to fit" ) );
    private JCheckBox cbEmbed = new JCheckBox( LT( "Embed image" ) );

    private URL origURL = null;
    private URL imageURL = null;
    private boolean origEmbed = false;

    public ImageDialogSheet( PropertyDialog owner, String title ) {
        super( owner, title );
        setLayout( new BorderLayout() );

        // ActionListener f�r Buttons hinzuf�gen
        bImageChooser.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e) {
                imageURL = chooseImage();
                ip.preview( imageURL );
            }} );

        bRemoveImage.addActionListener( new ActionListener(){
            public void actionPerformed(ActionEvent e) {
                imageURL = null;
                ip.preview( imageURL );
            }} );

        JPanel pButtons = createSubPanel( LT( "Image" ) );
        pButtons.setLayout( new TableLayout( "f", 10 ) );
        pButtons.add( bImageChooser );
        pButtons.add( bRemoveImage );
        pButtons.add( cbScale );
        pButtons.add( cbEmbed );

        JPanel pPreview = createSubPanel( LT( "Preview" ) );
        pPreview.setLayout( new BorderLayout() );
        pPreview.add( ip, BorderLayout.CENTER );

        JPanel pImage = new JPanel();
        pImage.setLayout( new BorderLayout() );
        pImage.add( pButtons, BorderLayout.NORTH );
        pImage.add( pPreview, BorderLayout.CENTER );
        
        add( pImage, BorderLayout.CENTER );
    }

    private boolean loadURLImage( WidgetModel model ) {
        try {
            origURL = imageURL = model.getURL( WidgetModel.ATTR_IMAGE );
            ip.preview( imageURL );
        } catch ( Exception e ) {
            origURL = imageURL = null;
        }
        return imageURL!=null;
    }

    private boolean loadInlineImage( WidgetModel model ) {
        origURL = imageURL = model.getURL( WidgetModel.ATTR_IMAGE );
        String data = model.getString( ImageWidget.ATTR_IMAGE_DATA, null );
        if ( data==null )
            return false;
        SimpleBinDecoder bd = new SimpleBinDecoder();
        byte[] bytes = bd.decode( data );
        Image img;
        try {
            img = getToolkit().createImage( bytes );
        } catch ( Exception e ) {
            return false;
        }
        ip.preview( img );
        return true;
    } 
    
    public void loadProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        cbScale.setSelected( wm.getBoolean( "scale", true ) );
        if ( wm.contains( ImageWidget.ATTR_IMAGE_DATA ) ) {
            cbEmbed.setSelected( origEmbed = true );
            if ( !loadInlineImage( wm ) )
                loadURLImage( wm );
        } else {
            cbEmbed.setSelected( origEmbed = false );
            loadURLImage( wm );
        }
    }

    public void saveProperties( Model model ) {
        WidgetModel wm = (WidgetModel)model;
        boolean embed = cbEmbed.isSelected();
        if ( origURL!=imageURL || origEmbed!=embed ) {
            (new ImageWidgetCommand( wm, imageURL, embed )).execute( null );
            Widget w = WidgetFactory.getPrototype( wm );
            if ( w!=null ) {
                double iw = (double)ip.getImageWidth();
                double ih = (double)ip.getImageHeight();
                if ( iw>0 && ih>0 ) {
                    Command cmd = w.getResizeCommand( wm, iw, ih );
                    cmd.execute( null );
                }
            }
        }
        wm.setBoolean( "scale", cbScale.isSelected() );
    }
    
    protected URL chooseImage() {
        ChangeImageAction cia = new ChangeImageAction();
        return cia.chooseImage();
    }
}

