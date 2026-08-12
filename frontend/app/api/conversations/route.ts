import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const revalidate = 0; // dynamic data

function getConversationsFilePath() {
  return path.join(process.cwd(), '..', 'backend', 'conversations.json');
}

export async function GET(req: Request) {
  try {
    const { searchParams } = new URL(req.url);
    const sessionId = searchParams.get('session_id');
    const userId = searchParams.get('user_id');

    const filePath = getConversationsFilePath();

    if (!fs.existsSync(filePath)) {
      return NextResponse.json({ conversations: [] });
    }

    const fileContent = fs.readFileSync(filePath, 'utf-8');
    let data = JSON.parse(fileContent || '[]');

    if (sessionId) {
      data = data.filter((item: { session_id?: string }) => item.session_id === sessionId);
    } else if (userId) {
      data = data.filter((item: { user_id?: string }) => item.user_id === userId);
    }

    return NextResponse.json({ conversations: data });
  } catch (error) {
    if (error instanceof Error) {
      return new NextResponse(error.message, { status: 500 });
    }
    return new NextResponse('Internal Server Error', { status: 500 });
  }
}
