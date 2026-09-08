package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

/**
 * Diese Klasse kapselt alle ben&ouml;tigten Operationen, um Transformationen im Raum darzustellen.
 * Es werden Translationen und Rotationen um die Koordinatenachsen unterst�tzt.
 * Beim Hinzuf&uuml;gen weiterer Transformationen ist zu beachten, da&szlig; die Klasse Point3D intern mit homogenen Koordinaten arbeitet;
 * Die Transformationsmatrizen sind also als 4x4 Arrays anzulegen.
 */
public class Transform3D
{
  private double[][] transformMatrix;  // 4x4 - Matrix f�r die 3D-Transformation in homogenen Koordinaten

/**
 * Konstruktor erzeugt die Identit�t
 */
  public Transform3D()
  {
    this.transformMatrix = getIdentity();
  }

  // privater Konstruktor, um eine Transformation mit beliebiger Matrix zu erzeugen
  private Transform3D(double[][] transformMatrix)
  {
    this.transformMatrix = transformMatrix;
  }

/**
 * Diese Methode verkn�pft zwei Transformationen
 * @param tr Transformation, mit der verkn�pft werden soll
 */
  public void concatenate(Transform3D tr)
  {
    this.transformMatrix = mMul(this.transformMatrix, tr.transformMatrix);
  }

/**
 * Diese Methode erzeugt eine Transformation, die eine Drehung um die X-Achse beschreibt
 * @param angleX Drehwinkel in Grad
 * @return Ein Transform3D-Objekt, das die Drehung beschreibt
 */
  public static Transform3D getRotateX(double angleX)
  {
    double[][] matrix = new double[4][4];
    double c = Math.cos(Math.toRadians(angleX));
    double s = Math.sin(Math.toRadians(angleX));
    matrix[0][0] = 1;                    // 1, 0, 0, 0
    matrix[1][1] = c; matrix[2][1] =-s;  // 0, c,-s, 0
    matrix[1][2] = s; matrix[2][2] = c;  // 0, s, c, 0
		matrix[3][3] = 1;                    // 0, 0, 0, 1

    return new Transform3D(matrix);
  }

/**
 * Diese Methode erzeugt eine Transformation, die eine Drehung um die Y-Achse beschreibt
 * @param angleY Drehwinkel in Grad
 * @return Ein Transform3D-Objekt, das die Drehung beschreibt
 */
  public static Transform3D getRotateY(double angleY)
  {
    double[][] matrix = new double[4][4];
    double c = Math.cos(Math.toRadians(angleY));
    double s = Math.sin(Math.toRadians(angleY));
    matrix[0][0] = c; matrix[2][0] = s;  // c, 0, s, 0
    matrix[1][1] = 1;                    // 0, 1, 0, 0
    matrix[0][2] =-s; matrix[2][2] = c;  //-s, 0, c, 0
		matrix[3][3] = 1;                    // 0, 0, 0, 1
		
    return new Transform3D(matrix);
  }

/**
 * Diese Methode erzeugt eine Transformation, die eine Drehung um die Z-Achse beschreibt
 * @param angleZ Drehwinkel in Grad
 * @return Ein Transform3D-Objekt, das die Drehung beschreibt
 */
  public static Transform3D getRotateZ(double angleZ)
  {
    double[][] matrix = new double[4][4];
    double c = Math.cos(Math.toRadians(angleZ));
    double s = Math.sin(Math.toRadians(angleZ));
    matrix[0][0] = c; matrix[1][0] =-s;  // c,-s, 0, 0
    matrix[0][1] = s; matrix[1][1] = c;  // s, c, 0, 0
    matrix[2][2] = 1;                    // 0, 0, 1, 0
		matrix[3][3] = 1;                    // 0, 0, 0, 1

    return new Transform3D(matrix);
  }

/**
 * Diese Methode erzeugt eine Transformation, die eine Translation um die angegebenen Werte beschreibt
 * @param dx Verschiebung entlang der X-Achse
 * @param dy Verschiebung entlang der Y-Achse
 * @param dz Verschiebung entlang der Z-Achse
 * @return Ein Transform3D-Objekt, das die Verschiebung beschreibt
 */
	public Transform3D getTranslate(double dx, double dy, double dz)
	{
    double[][] matrix = new double[4][4];
		matrix = getIdentity();
		matrix[0][3] = dx;                   // 1, 0, 0, 0
		matrix[1][3] = dy;                   // 0, 1, 0, 0
		matrix[2][3] = dz;                   // 0, 0, 1, 0
                                         //dx,dy,dz, 1
    return new Transform3D(matrix);
	}		

/**
 * Diese Methode f&uuml;gt einer bestehenden Transformation eine Rotation um die X-Achse hinzu
 * @param angleX Drehwinkel in Grad
 */
  public void rotateX(double angleX)
  {
    Transform3D tr = getRotateX(angleX);
    this.concatenate(tr);
  }

/**
 * Diese Methode f&uuml;gt einer bestehenden Transformation eine Rotation um die Y-Achse hinzu
 * @param angleY Drehwinkel in Grad
 */
  public void rotateY(double angleY)
  {
    Transform3D tr = getRotateY(angleY);
    this.concatenate(tr);
  }

/**
 * Diese Methode f&uuml;gt einer bestehenden Transformation eine Rotation um die Z-Achse hinzu
 * @param angleZ Drehwinkel in Grad
 */
  public void rotateZ(double angleZ)
  {
    Transform3D tr = getRotateZ(angleZ);
    this.concatenate(tr);
  }

/**
 * Diese Methode f&uuml;gt einer bestehenden Transformation eine Verschiebung um die angegebenen Werte hinzu
 * @param dx Verschiebung entlang der X-Achse
 * @param dy Verschiebung entlang der Y-Achse
 * @param dz Verschiebung entlang der Z-Achse
 */
	public void translate(double dx, double dy, double dz)
	{
		Transform3D tr = getTranslate(dx, dy, dz);
		this.concatenate(tr);
	}

/**
 * Diese Methode wendet die Transformation auf ein Point3D-Objekt an
 * @param src Der Originalpunkt
 * @param dest Der resultierende Punkt
 */
  public Point3D transform (Point3D src)
  {
    double[] srcArray = {src.getX(), src.getY(), src.getZ(), src.getW()};
    double[] destArray = new double[4];

    for (int i = 0; i < 4; i++)
      for (int j = 0; j < 4; j++)
        destArray[i] += this.transformMatrix[i][j] * srcArray[j];

    return new Point3D(destArray[0], destArray[1], destArray[2], destArray[3]);
  }

  // liefert das Ergebnis der Matrizenmultiplikation von m1 und m2 zur�ck
  private double[][] mMul(double[][] m1, double[][] m2)
  {
    double[][] result = new double[4][4];

    for (int i = 0; i < 4; i++)
      for (int j = 0; j < 4; j++) 
        for (int k = 0; k < 4; k++)
          result[i][j] += m1[k][j] * m2[i][k];
					
    return result;
  }

  // erzeugt die Identit�ts-Matrix
  private double[][] getIdentity()
  {
    double[][] matrix = new double[4][4];

    for (int i = 0; i < 4; i++)  // Hauptdiagonale mit "1" f�llen
      matrix[i][i] = 1;

    return matrix;
  }


/* -----------------------------------Testcode-------------------------
  public static void main(String args[])
  {
    Transform3D tr = new Transform3D();
    //tr.translate(2,0,0);
		//tr.rotateY(90);
		//tr.rotateX(90);
		//tr.rotateZ(90);
		//tr.translate(1,2,3);
    Point3D src = new Point3D (0,0,0);
    Point3D dest = new Point3D(1234,1234,1234);
    dest = tr.transform(src);
    System.out.println("X: "+dest.getX()+"   Y: "+dest.getY()+"   Z: "+dest.getZ()+"   W: "+dest.getW());


// debugcode--------------------------------------
    for (int y = 0; y < 4; y++){
      for (int x = 0; x < 4; x++){
        System.out.print(tr.transformMatrix[x][y]+" ");
      }
      System.out.println();
    }
// ende-------------------------------------------

  }
 */


}
