package de.uniwuerzburg.physik.pakma.gui.widget;


import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.net.*;
import java.util.*;

import javax.swing.*;
import javax.swing.filechooser.FileFilter;

import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

// Achtung: in Überarbeitung, siehe unten, im Anschluß an die public Klasse

/**
 * @author crishn
 *
 * class MultiImageWidget.java (Project JPakma)
 * Diese Klasse laedt mehrere Bilder gleicher Signatur aus einem Zipfile.
 */
public class MultiImageWidget extends ImageWidget {

	public static final String DOF_INDEX = "DOF index";
	public static final String IBE_NAME = "ibe name";
	
	protected static final int DUMMY_IMAGE_WIDTH = 300;
	protected static final int DUMMY_IMAGE_HEIGHT = 200;
	protected static final int DUMMY_LINE_WIDTH = 10;
	protected static final Color DUMMY_FG_COLOR = Color.red;
	protected static final Color DUMMY_BG_COLOR  = Color.white;
	
	
	// Zip-Archiv URL
	public final static String ATTR_ZIP_URL = "ziparchive";
	//Index fuer das zu zeigende Bild
	public final static String ATTR_IMAGE_SIG_INDEX = "index";
	//Signatur (wird evtl. nicht verwendet) 
	public final static String ATTR_IMAGE_SIG = "signature";

	protected URL zipURL = null;
	protected ZipHandler zipHandler = null;
	protected File ziptemp = null;
	protected Hashtable images = null;
	protected int[] signatureIndex = null;
	private BufferedImage dummy = null;

	/**
	 * Konstruktor
	 */
	public MultiImageWidget() {
		super(null);
		createDummy();
	}

	/**
	 * Konstruktor
	 * @param model Das zugrundeliegende WidgetModel
	 */
	public MultiImageWidget(WidgetModel model) {
		super(model);
		createDummy();
	}
	
	/**
	 * Malt ein Defaultbild (rotes Kreuz in rotem Rahmen),
	 * falls es nichts anzuzeigen gibt
	 */
	private void createDummy(){
		dummy = new BufferedImage(DUMMY_IMAGE_WIDTH,DUMMY_IMAGE_HEIGHT,BufferedImage.TYPE_INT_RGB);
		Graphics2D graph = dummy.createGraphics();
		graph.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
		graph.setColor(DUMMY_BG_COLOR);
		graph.fillRect(0,0,DUMMY_IMAGE_WIDTH, DUMMY_IMAGE_HEIGHT);
		graph.setColor(DUMMY_FG_COLOR);
		//top left to bottom right
		Polygon p1 = new Polygon();
		p1.addPoint(0,0);
		p1.addPoint(DUMMY_IMAGE_WIDTH, DUMMY_IMAGE_HEIGHT-DUMMY_LINE_WIDTH);
		p1.addPoint(DUMMY_IMAGE_WIDTH, DUMMY_IMAGE_HEIGHT);
		p1.addPoint(0, DUMMY_LINE_WIDTH);
		graph.fillPolygon(p1);
		//bottom left to top right
		Polygon p2 = new Polygon();
		p2.addPoint(0, DUMMY_IMAGE_HEIGHT);
		p2.addPoint(0, DUMMY_IMAGE_HEIGHT-DUMMY_LINE_WIDTH);
		p2.addPoint(DUMMY_IMAGE_WIDTH, 0);
		p2.addPoint(DUMMY_IMAGE_WIDTH, DUMMY_LINE_WIDTH);
		graph.fillPolygon(p2);
		//top horizontal
		graph.fillRect(0,0, DUMMY_LINE_WIDTH, DUMMY_IMAGE_HEIGHT);
		//bottom horizontal
		graph.fillRect(DUMMY_IMAGE_WIDTH-DUMMY_LINE_WIDTH, 0, DUMMY_LINE_WIDTH, DUMMY_IMAGE_HEIGHT);
		//left vertical
		graph.fillRect(0,0,DUMMY_IMAGE_WIDTH, DUMMY_LINE_WIDTH);
		//right vertical
		graph.fillRect(0,DUMMY_IMAGE_HEIGHT-DUMMY_LINE_WIDTH, DUMMY_IMAGE_WIDTH, DUMMY_LINE_WIDTH);
		setImg(dummy);
	}

	/**
	 * update()
	 * Setzt das aktuelle Bild oder keines, falls:
	 * - eine falsche Signatur vorliegt
	 * - der Index ausserhalb der Reichweite der Bildersequenz liegt
	 * - das Zipfile nicht vorliegt.
	 * @see de.uniwuerzburg.physik.pakma.gui.widget.Widget#update(java.util.Observable)
	 */
        protected void update(Observable o) {
            super.update(o);
            URL zipurl = model.getURL(ATTR_ZIP_URL, null);
            if(zipurl != null){
                //URL hat sich ge?ndert oder wurde bisher noch nicht eingelesen
                if(zipURL == null || !zipurl.equals(zipURL)){
                    loadURL(zipurl);
                }
            }
            String signature = model.getString(ATTR_IMAGE_SIG, null);
            if ( signature==null ) {
                //hole aktuellen Index, falls Bilder schon geladen sind
                if(signatureIndex != null && signatureIndex.length != 0){
                    for(int i=0; i< signatureIndex.length; i++){
                    	signatureIndex[i] = model.getInt(ATTR_IMAGE_SIG_INDEX+i, 0);
                        /*int currentIndex = model.getInt(ATTR_IMAGE_SIG_INDEX+i, 0);
                        if(currentIndex != -1){
                            signatureIndex[i] = currentIndex;
                        }*/
                    }
                    //zeige das Bild an, falls es existiert
                    showImage(getSignature(signatureIndex));
                }
            } else {
                /*
                 * Lese Signatur direkt ein
                 * Dies ist nur ein optionales Feature
                 */
                showImage(signature);
            }
        }

	/**
	 * Wird aufgerufen, um temporaere Dateien zu entsorgen
	 * @see java.lang.Object#finalize()
	 */
	protected void finalize(){
		try{
			images.clear();
			images = null;
			zipURL = null;
			cleanArchive();
		}catch(Exception e){}
	}
	
	protected void showImage(String signature){
		if(signature != null && signature.length() != 0){
			SignaturedImage simage= (SignaturedImage) images.get(signature);
			if(simage != null){
				setImg(simage.getImage());
			}else{
				setImg(dummy);
			}
		}else{
			setImg(dummy);
		}
	}

	protected void loadURL(URL zipurl){
		if(zipurl != null){
			zipURL = zipurl;
			try {
				cleanArchive();
				zipHandler = new ZipHandler();
				zipHandler.createArchive();
				try {
					ziptemp = File.createTempFile("cached", ".zip");
					ziptemp.deleteOnExit();
					InputStream instream = zipURL.openStream();
					FileOutputStream outstream = new FileOutputStream(ziptemp);
					byte[] data = new byte[1024];
					int read = 0;
					while((read = instream.read(data, 0, 1024)) != -1){
						outstream.write(data, 0, read);
					}
					instream.close();
					outstream.close();
					createArchive();
				} catch (FileNotFoundException e) {
				} catch (IOException e) {
				}
			} catch (Exception e) {
			}
		}
	}
	
	protected void createArchive(){
		if(ziptemp == null) return;
		try {
			zipHandler.unzip(ziptemp);
			File[] files = zipHandler.listFiles();
			if(files != null && files.length != 0){
				images = new Hashtable();
				SignaturedImage simage = null;
				for(int i=0; i< files.length; i++){	
					try {
						simage = new SignaturedImage(files[i]);
						images.put(simage.getSignature(), simage);
					} catch (Exception e) {
					}
				}
				if(!images.isEmpty()){
					// hole Anzahl der Freiheitsgrade
					if(simage != null){
						signatureIndex = simage.getIndices();
						// default Initialisierung
						//setze Indizes-Werte aus dem Skript oder 0
						for(int i= 0; i< signatureIndex.length; i++){
							int current = model.getInt(ATTR_IMAGE_SIG_INDEX + i, 0);
							signatureIndex[i] = current;
						}
					}
				// falls es keine Bilder gibt, loesche das Hashtable	
				}else{
					images = null;
				}
				/* Lese Header Informationen aus, falls vorhanden */
				if(model == null) return;
				String experimentName = zipHandler.getExperimentName();
				String[] dof = zipHandler.getDOFNames();
				if(experimentName != null){
					model.setString(IBE_NAME, experimentName);
				}
				if(dof != null && dof.length > 0){
					for(int i=0; i<dof.length; i++){
						model.setString(DOF_INDEX + (i+1), dof[i]);
					}
				}
			}
		} catch (Exception e) {
		}
		
	}

	/*protected void createArchive(){
		if(ziptemp != null){
			try{
				temporary = ZipHandler.unzip(ziptemp);
			}catch(Exception e){
				temporary = null;
				return;
			}
		}
		if(temporary != null){
			File[] files = temporary.listFiles();
			if(files != null && files.length != 0){
				images = new Hashtable();
				SignaturedImage simage = null;
				for(int i=0; i< files.length; i++){	
					try {
						simage = new SignaturedImage(files[i]);
						images.put(simage.getSignature(), simage);
					} catch (Exception e) {
					}
				}
				if(!images.isEmpty()){
					// hole Anzahl der Freiheitsgrade
					if(simage != null){
						signatureIndex = simage.getIndices();
						// default Initialisierung
						//setze Indizes-Werte aus dem Skript oder -1
						for(int i= 0; i< signatureIndex.length; i++){
							int current = model.getInt(ATTR_IMAGE_SIG_INDEX + i, -1);
							signatureIndex[i] = current;
						}
					}
				// falls es keine Bilder gibt, loesche das Hashtable	
				}else{
					images = null;
				}
			}
		}
	}*/

	protected void cleanArchive(){
		/*
		if(temporary != null){
			File[] files = temporary.listFiles();
			if(files != null && files.length != 0){
				for(int i=0; i< files.length; i++){
					files[i].delete();
				}
			}
			files = null;
			temporary.delete();
			temporary = null;
		}
		*/
		if(zipHandler != null)
			zipHandler.cleanArchive();
		if(ziptemp != null){
			ziptemp.delete();
		}
	}
	
	private String getSignature(int[] indices){
		if(indices == null || indices.length == 0){
			return null;
		}
		String str = "";
		for(int i=0; i< indices.length; i++){
			str += "_" + String.valueOf(indices[i]);
		}
		//erstes "_" abschneiden
		return str.substring(1);
	}

	/* (non-Javadoc)
	 * @see de.uniwuerzburg.physik.pakma.gui.widget.Widget#createPropertyDialog()
	 */
	public PropertyDialog createPropertyDialog() {
		//return super.createPropertyDialog();
		Model model  = getModel();
		PropertyDialog dialog = super.createPropertyDialog();
		if(dialog == null){
			dialog = new PropertyDialog(model);
		}
		//create the sheet
		MultiImageSheet sheet = new MultiImageSheet(dialog, LT("Zip file"));
		dialog.addSheet(sheet, PropertyDialog.FRONT);
		return dialog;
	}
	

	protected class SignaturedImage{
		private String signature = null;
		private String name = null;
		private int[] indices = null;
		private Image image = null; 
		
		protected SignaturedImage(File file) throws Exception{
			Image image = Toolkit.getDefaultToolkit().createImage(file.toString());
			this.image = image;
			parseString(file.getName());
		}
		
		
		protected SignaturedImage(Image image, String str){
			this.image = image;
			parseString(str);
		}
		
		private void parseString(String str){
			String tmp = str.replaceAll(".jpg", "");
			String[] temp = tmp.split("_");
			ArrayList list = new ArrayList();
			if(temp != null && temp.length != 0){
				signature = "";
				for(int i=0; i< temp.length; i++){
					try {
						int index = Integer.parseInt(temp[i]);
						list.add(new Integer(index));
						signature +=  temp[i] + "_";
					} catch (NumberFormatException e) {
						name = new String(temp[i]);
					}
				}
				// letztes "_" abschneiden
				signature = signature.substring(0, signature.length()-1);
				if(!list.isEmpty()){
					indices = new int[list.size()];
					for(int i=0; i< list.size(); i++){
						indices[i] = ((Integer) list.get(i)).intValue();
					}
				}
			}
			list.clear();
			list = null;
			temp = null;
		}
		
		protected int[] getIndices(){
			return indices;
		}
		
		protected Image getImage(){
			return image;
		}
		
		protected String getSignature(){
			return signature;
		}
		
		protected String name(){
			return this.name;
		}
		
	}

	public class MultiImageSheet extends ImageDialogSheet{

		private JTextField zipfileField = null;
		private JFileChooser fileChooser = null;
		private JButton button = null;
		protected URL zipURL = null;

		public MultiImageSheet(PropertyDialog owner, String title){
			super(owner, title);
			JPanel panel = createSubPanel(LT("Image matrix") + " " + LT("resource file"));
			zipfileField = new JTextField();
			fileChooser = new JFileChooser();
			fileChooser.addChoosableFileFilter(new FileFilter(){
				public boolean accept(File file){
					if(file.isDirectory()) return true;
					String name = file.getName();
					if(name.toLowerCase().endsWith(".ibe")) return true;
					return false;
				}
				public String getDescription(){
					return LT("Image matrix") + " " + LT("resource file") + " (.ibe)";
				}
			});
			button = new JButton(LT("Open"));
			button.addActionListener(new ActionListener(){
				public void actionPerformed(ActionEvent evt){
					loadZipURL();
				}
			});
			panel.setLayout ( new TableLayout("lf", 10));
			panel.add(new JLabel("URL:"));
			panel.add(zipfileField);
			panel.add(new JLabel(LT("File")+":"));
			panel.add(button);
			add(panel);
		}

		/* (non-Javadoc)
		 * @see de.uniwuerzburg.physik.pakma.gui.dlg.PropertyDialogSheet#loadProperties(de.uniwuerzburg.physik.pakma.model.Model)
		 */
		public void loadProperties(Model model) {
			super.loadProperties(model);
			WidgetModel wm = (WidgetModel)model;
			URL url = wm.getURL(MultiImageWidget.ATTR_ZIP_URL, null);
			if(url != null){
				zipURL = url;
				zipfileField.setText(zipURL.toString());
			}
		}

		/* (non-Javadoc)
		 * @see de.uniwuerzburg.physik.pakma.gui.dlg.PropertyDialogSheet#saveProperties(de.uniwuerzburg.physik.pakma.model.Model)
		 */
		public void saveProperties(Model model) {
			super.saveProperties(model);
			WidgetModel wm = (WidgetModel)model;
			if(zipURL != null){
				String textURL = zipfileField.getText();
				try {
					zipURL = new URL(textURL);
				} catch (MalformedURLException e) {
				}
			}
			wm.beginTransaction();
			try {
				wm.setURL(MultiImageWidget.ATTR_ZIP_URL, zipURL);
			} catch (RuntimeException e) {
			}
			wm.endTransaction();
		}
		
		private void loadZipURL(){
			fileChooser.showOpenDialog(this);
			File selected = fileChooser.getSelectedFile();
			if(selected != null){
				if(selected.toString().endsWith(".ibe") || selected.toString().endsWith(".IBE")){
					try {
						zipURL = selected.toURL();
						zipfileField.setText(zipURL.toString());
					} catch (MalformedURLException e) {
					}
				}
			}
		}

	}
	

}

// ----------------------------------------------------------------------------
// ------- Wird ersetzt werden durch das unten und ZipperyDoo -----------------
// ------------- Bis jetzt ist es nur eine Baustelle ... ----------------------
// ----------------------------------------------------------------------------

/*
package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.net.*;
import java.util.*;

import javax.swing.*;
import javax.swing.filechooser.FileFilter;

import de.uniwuerzburg.physik.pakma.gui.dlg.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

public*/ class _MultiImageWidget extends ImageWidget {
	public final static String ATTR_ZIP_URL = "archive";
	public final static String ATTR_IBE_INDEX_BASE = "index";
    private final static String[] ATTR_IBE_INDEX = {
        ATTR_IBE_INDEX_BASE+"0", ATTR_IBE_INDEX_BASE+"1",
        ATTR_IBE_INDEX_BASE+"2", ATTR_IBE_INDEX_BASE+"3",
        ATTR_IBE_INDEX_BASE+"4", ATTR_IBE_INDEX_BASE+"5",
        ATTR_IBE_INDEX_BASE+"6", ATTR_IBE_INDEX_BASE+"7",
        ATTR_IBE_INDEX_BASE+"8"
    };
	protected URL zipURL = null;
	protected ZipHandler zipHandler = null;
	protected File ziptemp = null;
	protected Hashtable images = null;
    protected String index = null;
    protected int dimensions = 1;

	public _MultiImageWidget() {
		super( null );
	}

	public _MultiImageWidget( WidgetModel model ) {
		super( model );
	}

    protected void update( Observable o ) {
        super.update( o );

        URL zipurl = model.getURL( ATTR_ZIP_URL, null );
        if ( zipurl!=null ) {
            if ( zipURL==null || !zipurl.equals( zipURL ) )
                loadURL( zipurl );
        } else
            loadURL( null );

        StringWriter idx = new StringWriter( 64 );
        for ( int i=0; i<ATTR_IBE_INDEX.length; i++ ) {
            if ( !model.contains( ATTR_IBE_INDEX[i] ) )
                break;
            // da fehlt noch was...
        }
        String tmp_s = idx.toString();
        if ( index==null || !index.equals( tmp_s ) ) {
            index = tmp_s;
            repaint();
        }
    }

    protected void paintWidget( Graphics2D g ) {
        if ( images==null ) {
            // Kreuz zeichnen
        } else
            super.paintWidget( g );
    }
    
    protected void finalize() throws Throwable {
        images.clear();
        images = null;
        zipURL = null;
        cleanArchive();
	}

	protected void loadURL( URL url ) {
        cleanArchive();
		if ( url!=null ) {
			zipURL = url;
			try {
				zipHandler = new ZipHandler();
				zipHandler.createArchive();
				try {
					ziptemp = File.createTempFile( "cached", ".zip" );
					ziptemp.deleteOnExit();
					InputStream instream = zipURL.openStream();
					FileOutputStream outstream = new FileOutputStream( ziptemp );
					byte[] data = new byte[1024];
					int read = 0;
					while( (read = instream.read( data, 0, 1024 ) )!=-1 ) {
						outstream.write( data, 0, read );
					}
					instream.close();
					outstream.close();
					createArchive();
				} catch ( FileNotFoundException e ) {
				} catch ( IOException e ) {
				}
			} catch ( Exception e ) {
			}
		}
	}

	protected void createArchive() {
		if ( ziptemp==null )
            return;
		try {
			zipHandler.unzip( ziptemp );
			File[] files = zipHandler.listFiles();
			if ( files!=null && files.length!=0 ) {
				images = new Hashtable();
				SignaturedImage simage = null;
				for( int i=0; i<files.length; i++ ) {	
					try {
						simage = new SignaturedImage( files[i] );
						images.put( simage.getIndex(), simage );
					} catch ( Exception e ) {
					}
				}
				if( images.isEmpty() )
					images = null;
			}
		} catch (Exception e) {
		}
	}

	protected void cleanArchive(){
        images = null;
		if ( zipHandler!=null )
			zipHandler.cleanArchive();
		if ( ziptemp!=null )
			ziptemp.delete();
	}

	public PropertyDialog createPropertyDialog() {
		PropertyDialog dialog = super.createPropertyDialog();
		if ( dialog==null )
			dialog = new PropertyDialog( getModel() );
		/*MultiImageSheet sheet = new MultiImageSheet( dialog, LT( "Zip file" ) );
		dialog.addSheet( sheet, PropertyDialog.FRONT );*/
		return dialog;
	}

	protected class SignaturedImage {
		private String fname = null;
		private String name = null;
        private String index = null;
		private Image image = null;
        private int[] indices = null;
		
		protected SignaturedImage( File file ) throws Exception {
            fname = file.getName();
			index = parseString( fname );
		}
		
		protected SignaturedImage( Image image, String str ) {
			this.image = image;
			index = parseString( str );
		}
		
		public Image load() {
            Image img;
            try {
                img = Toolkit.getDefaultToolkit().createImage( fname );
            } catch ( Exception e ) {
                img = null;
            }
            return img;
        }

		private String parseString( String str ) {
			String tmp = str.replaceAll(".jpg", "");
			String[] temp = tmp.split("_");
			ArrayList list = new ArrayList();
			if(temp != null && temp.length != 0){
				String signature = "";
				for(int i=0; i< temp.length; i++){
					try {
						int index = Integer.parseInt(temp[i]);
						list.add(new Integer(index));
						signature +=  temp[i] + "_";
					} catch (NumberFormatException e) {
						name = new String(temp[i]);
					}
				}
				// letztes "_" abschneiden
				signature = signature.substring(0, signature.length()-1);
				if(!list.isEmpty()){
					indices = new int[list.size()];
					for(int i=0; i< list.size(); i++){
						indices[i] = ((Integer) list.get(i)).intValue();
					}
				}
			}
			list.clear();
			list = null;
			temp = null;
            return "dummy";
		}
		
		protected int[] getIndices(){
			return indices;
		}

        protected String getIndex(){
			return "dummy";
		}
        
		protected Image getImage(){
			return image;
		}
		
		protected String name(){
			return this.name;
		}
    }
}
