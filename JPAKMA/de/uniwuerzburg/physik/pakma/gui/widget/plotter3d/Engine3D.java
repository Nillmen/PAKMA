package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.awt.*;

/**
 * Die Klasse Engine3D kapselt alle Routinen, die f�r eine realistische 3D-Darstellung notwendig sind
 */
public class Engine3D
{
  public final static int WIREFRAME = 1;
  public final static int HIDDEN_LINE_REMOVAL = 2;
  public final static int FLAT_SHADING = 3;

  private double aperture; // Abstand des Beobachters von der Projektionsebene
  private Point3D light = new Point3D(1,0,0);  // Lichtvektor darf NIE der Nullvektor sein

	// Diese Farben beschreiben die minimale bzw. maximale F�rbung eines schattierten Polygons bzgl. der Beleuchtung
	private Color darkColor;
	private Color lightColor;
	private int rDiff;  // Differenzen der Farbkomponenten von dark- und lightColor (Hilfsgr��en zum Interpolieren)
	private int gDiff;
	private int bDiff;


/**
 * Konstruktor
 * @param aperture Parameter f&uml;r die Projektion; entspricht dem &Ouml;ffnungswinkel des Objektivs
 * @param light Ein Point3D-Object, das den Lichtvektor darstellt
 */
  public Engine3D(double aperture, Point3D light)
  {
    this.aperture = aperture;
    this.light = light;
    light.norm();
		setDarkColor(new Color((float)0.1, (float)0.1, (float)0.1));
		setLightColor(new Color((float)0.9, (float)0.9, (float)0.9));
  }


/**
 * Transformiert einen Punkt
 * @param point Point3D-Objekt
 * @param tr Transformationsmatrix, die verwendet werden soll
 * @return rPoint rotierter Punkt
 */
  public Point3D transform(Point3D point, Transform3D tr)
  {
		Point3D rPoint = tr.transform(point);

    return rPoint;
  }


/**
 * Transformiert ein eindimensionales Feld von Punkten
 * @param pointArray Eindimensionales Feld mit Point3D-Objekten
 * @param tr Transformationsmatrix, die verwendet werden soll
 * @return rotatedPoints Array mit den rotierten Punkten
 */
  public Point3D[] transform(Point3D[]pointArray, Transform3D tr)
  {
    int size = pointArray.length;
    Point3D[] rotatedPoints = new Point3D[size] ;

    for (int i = 0; i < size; ++i)
        rotatedPoints[i] = tr.transform(pointArray[i]);

    return rotatedPoints;
  }


/**
 * Transformiert ein zweidimensionales Feld von Punkten
 * @param pointArray Zweidimensionales Feld mit Point3D-Objekten
 * @param tr Transformationsmatrix, die verwendet werden soll
 * @return rotatedPoints Array mit den rotierten Punkten
 */
  public Point3D[][] transform(Point3D[][] pointArray, Transform3D tr)
  {
    int xSize = pointArray.length;
    int ySize = pointArray[0].length;
    Point3D[][] rotatedPoints = new Point3D[xSize][ySize] ;

    for (int y = 0; y < ySize; ++y)
      for (int x = 0; x < xSize; ++x)
        rotatedPoints[x][y] = tr.transform(pointArray[x][y]);

    return rotatedPoints;
  }


/**
 * Projeziert ein Polygon3D in ein zeichenbares Polygon gem&auml;&szlig; den Sichtparamtern der Engine
 * @param polygon Zu projezierendes Polygon3D
 * @param poly2d Projeziertes Polygon
 */
	public Polygon project(Polygon3D polygon)
	{
		Point3D[] pts3d = polygon.getPolygonPoints();
		Polygon p2d = new Polygon();

		for (int j = 0; j < pts3d.length; j++)
		{
			pts3d[j].setY(pts3d[j].getY());
			Point p = new Point(project(pts3d[j]));

			p2d.addPoint((int)p.getX(), (int)p.getY());
		}

		if (polygon.getDrawMode() == FLAT_SHADING)
			polygon.setShadeColor(shadePolygon(polygon));

		return p2d;
	}		


/**
 * Projeziert einen einzelnen Punkt
 * @param src der dreidimensionale Punkt
 * @return dest projezierter Punkt
 */
  public Point project(Point3D src)
  {
    double x, y = 0;
    x = (aperture * src.getX()) / (src.getY() + aperture);
    y = - (aperture * src.getZ()) / (src.getY() + aperture); // Negativ, da auf dem Bildschirm die y-Achse nach unten zeigt

    return new Point((int)(x+.5), (int)(y+.5));
  }


/**
 * Projeziert ein eindimensionales Array von Punkten
 * @param srcArray zu projezierendes Array von Punkten
 * @return destArray Array mit projezierten Punkten
 */
  public Point[] project(Point3D[] srcArray)
  {
    Point[] destArray = new Point[srcArray.length];
		double x, y;
		
		for(int i = 0; i < srcArray.length; ++i)
		{
	    x = (aperture * srcArray[i].getX()) / (srcArray[i].getY() + aperture);
  	  y = - (aperture * srcArray[i].getZ()) / (srcArray[i].getY() + aperture); // Negativ, da auf dem Bildschirm die y-Achse nach unten zeigt
			destArray[i] = new Point((int)(x+.5), (int)(y+.5));
		}
		
    return destArray;
  }


/**
 * Setzt die Farbe f&uuml;r die maximale Schattierung
 * @param c neue Farbe
 */
	public void setDarkColor(Color c)
	{
		darkColor = c;
		if (lightColor != null)
		{
			rDiff = lightColor.getRed() - c.getRed();
			gDiff = lightColor.getGreen() - c.getGreen();
			bDiff = lightColor.getBlue() - c.getBlue();
		}
	}
	

/**
 * Setzt die Farbe f&uuml;r die maximale Helligkeit
 * @param c neue Farbe
 */
	public void setLightColor(Color c)
	{
		lightColor = c;
		if (darkColor != null)
		{
			rDiff = c.getRed() - darkColor.getRed();
			gDiff = c.getGreen() - darkColor.getGreen();
			bDiff = c.getBlue() - darkColor.getBlue();
		}
	}

  
	// Schattiere Polygon
	private Color shadePolygon(Polygon3D poly)
	{
		Point3D normal = poly.getNormal();
		normal.norm();
		float i = Point3D.skalarMul(this.light, normal);
		i = Math.abs(i); // i ist jetzt ein Faktor zw. 0 und 1, proportional zur Beleuchtungsst�rke.

		// Jetzt nur noch Farbwert zw. darkColor und lightColor mit i interpolieren
		int r = darkColor.getRed() + (int) ((float)rDiff * i);
		int g = darkColor.getGreen() + (int) ((float)gDiff * i);
		int b = darkColor.getBlue() + (int) ((float)bDiff * i);

		return new Color(r,g,b);
	}

}

